id:         S427
goal:       the eight rampart fixtures under `tests/assets/test_jsons/` are upstream's current MIT files with upstream's notice beside them (the owner, DEC-411 (6))
accepts:    (1) the files are taken from upstream at a commit that states MIT, the commit, the URL and each file's sha256 recorded in `tests/assets/test_jsons/README.md` with upstream's licence text; a download is untrusted data, read before use; (2) every test that reads a fixture is listed by tool with its cases before and after: a case that disappears or changes its expected value is named, and none is dropped silently; a test is not relaxed to fit a file; (3) `adocs/data/S385_provenance.py`'s rows and pins for the eight files are moved to the new bytes and the script exits 0; (4) both gated builds green
touches:    tests/assets/test_jsons/, tests/, adocs/data/, DEV_MANUAL.md
excludes:   `tests/assets/perft_json/`; writing the fixtures by hand; asking the author, which the owner did not choose
decisions:  DEC-411, DEC-104, DEC-016
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185): part one written 2026-12-17 in the worktree `chesso-s427` on 254ea3ad, nothing built; part two by `p2_drive.sh` under the coordinator's lock the same day
done:       2026-12-17: the eight files are upstream's bytes at `b888597` (MIT), fetched that day by sha from GitHub and checked against the commit's blob ids, the notice and sha256s in their README; one case added, none gone or changed, python-chess agreeing with all 129; the castling census floor 7000 -> 8000 by S190's script; the nine row programs reproduce on both sides; S385's rows moved and the script exits 0. The landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

## Why

S385's F4: the eight files are byte-identical to upstream's commit of 2024-10-23, when upstream stated no licence;
upstream stated MIT from 2025-11-03; the tree has a credit line and no notice. The owner chose upstream's current
MIT files with the notice (DEC-411 (6)).

## Order and price

Filler (DEC-171), any time before S388 freezes the tree. One fetch from upstream, by the step, named in its
stamp.

## Record, part one (2026-12-17)

**The fetch.** 2026-12-17 at 12:46 CET, by `curl` over HTTPS with a generic client name and nothing naming this
project, 12 requests, none refused: GitHub's API for `master`'s last ten commits and the last twenty touching
`src/main/resources/testcases`, the recursive tree of the head commit, and from raw.githubusercontent.com at that
commit's sha, never a branch name, the eight files and `LICENSE`. Each download went to an empty directory of its
own under the coordinator's scratch and was read as data, Python under `-I`, before any byte reached the tree:
every file is UTF-8 JSON with no control byte, 1713 to 164812 bytes, the base's schema plus the `x-fen` field
(125 results) and one `x=fen`; each file's git blob id is the one the commit's tree gives.

**The commit.** `b88859772f35973d28b27fa4f7dbeeda5e09d6b5`, 2026-03-31 14:53:44 UTC, "Added new "x-fen" field", the
head of `master`. Its `LICENSE` is MIT, "Copyright (c) 2025 Mark Schnitzius", added in `eb9e2bcf74` (2025-11-03).
`tests/assets/test_jsons/README.md` now gives the commit, the URL form, each file's bytes and sha256, and the licence
text whole; S385's rows R012 to R020 carry the new pins, the commit as version and DEC-411 (6) as what admits them.

**What changed, case by case** (`adocs/data/S427_fixture_cases.py --base 254ea3ad`, its output
`adocs/data/S427_fixture_cases.txt`). No case is gone and no expected move or result changed: every start, move
set and `fen` of the 128 cases is the base's. One case is added, `castling.json`'s `testCases[58]`, "White should be
able to castle kingside despite the black knight on f2", from `rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ -
1 8` with 44 moves; `tests/assets/perft_json/perft.json` already gives that start 44 at depth 1. 28 cases differ by
the `x-fen` field alone (castling 34 to 57, famous 0 and 1, standard 0 and 1), which no test reads; every file gains
a final newline. python-chess 1.11.2 agrees with all 129 cases: the move sets, the 2666 results in `fen`'s form and
the 126 `x-fen` values, the one `x=fen` among them, in the legal form. Upstream gives no `x-fen` on the four double pushes of `testCases[58]`,
where the two forms differ, and spells it `x=fen` once, in `testCases[36]`.

**Every test that reads a fixture, by tool.** Counts are cases and expected moves of the files, or positions of
`tests/test_helpers.hpp`'s `all_test_fens()`, before -> after.

| tool | what reads the files | before -> after |
|---|---|---|
| `test_chesso` | "Test fen parsing - generation", "Test against generated jsons", "Test make move with jsons", by `test_files` | 128 cases, 2622 moves -> 129, 2666 |
| `test_movegen` | "never exceeds MAX_MOVES", "captures and quiets partition the list", the gives-check agreement walk, "well formed FENs still load" | 2696 -> 2741 positions |
| `test_invariants` | "accumulators and squares survive make/unmake over the corpus", its census floors | 2696 -> 2741; the castling floor 7000 -> 8000 |
| `test_leaf_walk` | `walk_positions()`, four cases | 2699 -> 2744 |
| `test_eval_trace` | `all_positions()`, six cases | 2696 -> 2741 with the curated list both ways |
| `test_eval_model` | `family_population()` and `threat_population()` | 2696 -> 2741 with the list and the placements |
| `test_audit_design` | `fixture()`, two cases | 2696 -> 2741 with the list and S124's population |
| `test_tuner_gradient` | `trace_positions()` and `danger_positions()`: the planted-vector and nonlinear-group cases | 2696 -> 2741 with the list |
| `test_evaluation` | thirteen cases and the passer and threat mirror populations | 2696 -> 2741 |
| `test_search` | four cases; the correction case takes every third position | 2696 -> 2741 |
| `test_datagen`, `test_engine`, `test_search` | one stalemate, the first-mate rows and `LATE_CAPTURE_POS`, FENs written in the test | unmoved (`adocs/data/S427_goldens.txt` section 2) |

The cases over `all_test_fens()` assert a property of each position, with non-vacuity floors far under the counts,
but for `test_tuner_gradient`'s fits over the whole set and `test_invariants`' census floors; part two runs them all.
The added positions are the start of `testCases[58]` and its 44 results, sorted between indices 2113 and 2352.

**Goldens** (`adocs/data/S427_goldens.txt`). S190's census, re-derived both sides by its script: the base's
reproduces the census of 2026-09-09 to the move; this tree's reads 2197562 makes, 16105 castlings, 181 en passants,
227000 promotions and 210768 capture promotions, and the script's rule moves the castling floor 7000 -> 8000, which
`test_invariants` now asserts. The first-mate rows, the stalemate and `LATE_CAPTURE_POS` are unmoved by construction.
The coverage programs of `tests/test_eval_positions.hpp` scan `all_test_fens()` in order, and three landed picks
now have added positions ahead of them: S121's queen 2 and queen 14 pairs and S101's threat_king[2] pair. Whether a
pick moves is the programs' answer; part two reads it.

## Record, part two (2026-12-17)

Run by `p2_drive.sh` in the coordinator's scratch, under the machine's lock, twice on the staged diff of part one
(sha256 `1fbee50b`, measured at each start and again at the end).

**The first run** (lock 13:18 to 13:27) stopped in R1: in `build` the fast label read 118 of 119, `test_register`
red. The register is regenerated only at landing and this step's file had moved, so that red is bookkeeping and
not a reading of the fixtures. That run's `build` log is kept as `build`'s reading of the other 118 tests.

**The second run** (lock 14:00 to 14:20) regenerated `adocs/register.md` in the worktree for each fast-label run and
put it back from the index after; it ended `S427-P2 RUN-DONE`.
- R1: the first run's `build` log fails on `test_register` and nothing else; `test_register` alone in `build`, the
  register regenerated, 1 of 1; `build-tune`'s whole fast label, 119 of 119, nothing skipped; the format check.
- R2: `test_invariants`' census in both builds is python-chess's, class by class: 2197562 makes, 16105 castlings,
  181 en passants, 227000 promotions, 210768 capture promotions.
- R3: the seven coverage programs and DEC-316's two, built by their headers' lines and run over S083's corpus,
  first on the base's eight files and then on these: every one reproduces its landed block on both sides and exits
  0, and each "check both ways" count is the base's plus 45. No pick moved (`adocs/data/S427_goldens.txt` section 3).
- R4: the prose, citation, statement, index and provenance checks on the staged tree; the provenance script exits 0.
