id:         S451
goal:       every place the harness and its tools name a commit by a short sha spells it one way, so a `REF=<sha>` run finds its cached build, a build stamp equals the name the harness gives its side, and a record written before the abbreviation grew to eight hex digits still compares with one written after
accepts:    (1) a failing test first, observed red on the tree before the fix: a sandbox repository with `core.abbrev=8` set in its own configuration (the widened repository, simulated) and a valid cached `.ref-builds/<seven-digit sha>`, against which `REF=<that sha> ./fastchess.sh` builds instead of reusing; and a second case in `tests/test_build_info_freshness.sh`'s form where the stamp is read against the name `fastchess.sh` gives the side; (2) the fix, in the form "Choices left open" names (the recommendation, unless the owner rules otherwise), and those tests green; (3) every site the inventory under "Why" names either moved by the fix or stated in this file as left, with the reason; (4) `tools/gate.sh`'s SPRT block check and `tools/ledger.py` shown, by a test, to accept a correct block whose shas are eight digits and to treat a seven-digit and an eight-digit spelling of one verdict as the same verdict; (5) INV-6: `chesso bench` unchanged, `No functional change`; (6) if the fix changes the argv `fastchess.sh` hands fastchess or the bytes of a binary a match plays, it lands inside part II's harness batch and is covered by that batch's one 1000-game A/A (DEC-143); (7) `DEV_MANUAL.md` and `MANUAL.md` checked; both gated builds green and `./clang-format.sh --check` clean
touches:    fastchess.sh, rating.sh, cmake/build_info.cmake, tools/gate.sh, tools/ledger.py, tests/test_fastchess_script.sh, tests/test_build_info_freshness.sh, tests/test_gate_script.sh, tests/test_ledger.py, DEV_MANUAL.md
excludes:   editing any script or reader under `adocs/data/` (the directory is append-only: `S199_drift.py`, `S267_reading.sh` and the run scripts keep their bytes, and a new reader is a new file); re-writing any row of a series file or any committed record; setting `core.abbrev` in the owner's global or system git configuration, or in the repository's own; any change to the engine's search or evaluation
decisions:  DEC-143, DEC-171, DEC-202, DEC-204, DEC-220, DEC-258, DEC-265
closes:     <!-- none: found by S374's implementer, 2026-12-11, not an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `d2cdeccc` in `chesso-s451`
done:       2026-12-17 -- on `d2cdeccc` (S363 and S355 on S361): option A with B's `verdict_key` change, the coordinator's ruling; (1) `tests/test_fastchess_script.sh` case 54, a sandbox at `core.abbrev=8` printing eight, red first on `d2cdeccc`'s script for the reason it names, `REF=<seven>` built again, then green, and `tests/test_build_info_freshness.sh` case 7, the stamp eight where seven is asked, red first then green, the stamp equal to the name `fastchess.sh`'s `head_sha` line gives; (2) the seven sites ask `--short=7`; (3) every site of the inventory moved or stated below as left, with what is new since it; (4) `tests/test_gate_script.sh` case 75 and `tests/test_ledger.py` `test_a_verdict_carried_again_at_eight_digits_is_one_row`, the latter red first; five mutants each killed by a named case; (5) no file under `src/` changes; (6) the argv differs in the two `name=` values only and every binary built after it in its stamp, so it lands in part II's harness batch under its one A/A (DEC-143); (7) `DEV_MANUAL.md` changed where it names a short sha or S451, `MANUAL.md` checked, no change; the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no step filed

## Why

**The fact.** On 2026-12-11 `git rev-parse --short` in this repository prints eight hex digits: `16804395` for
`1680439`, `81db9a3e` for `81db9a3`, `7214ce50` for `7214ce5`, `f548ff4f` for `f548ff4`, and `93889755` for HEAD.
With `-c core.abbrev=7` it prints `1680439` and `81db9a3`, so those prefixes are still unique at seven: the length
grew because of the object count, not because of a collision. `git count-objects -v` reads `in-pack: 17834`; git's
automatic length becomes eight past 2^14 = 16384 objects. Every record before 2026-12-10 carries seven digits.

**The first commit whose short name printed with eight is `2f874677`** (2026-12-10 20:34, "Record the owner's
rulings of 2026-12-10"). Its build stamp reads eight digits, in the first line of each of two records:
`adocs/data/S423_symbols.txt` "sources at 2f874677-dirty (RELEASE's build-info header)" and
`adocs/data/S423_bench6.txt` "built from commit 2f874677". Both are read from `generated/chesso_build_info.hpp`,
which `cmake/build_info.cmake` `head_sha` fills from `git rev-parse --short HEAD` (its `execute_process`). Its
parent `c1f26a22` is cited as `c1f26a2` in `2f874677`'s own diff of `adocs/status.md`. S126's SPRT of 2026-12-05
named its sides `cand-162777c+7e7549ac4688` (a working-tree candidate, `Chesso 162777c-dirty native`) and
`ref-162777c` (`adocs/data/S126_sprt.log`, its banner and game lines). What was printed between 20:34 and the
S423 build is not recorded, so `2f874677` is the first commit recorded at eight. It may not be the first that
printed at eight.

**Inventory, by `git grep` and by reading at `93889755`.** Read, not run, except where marked.

*Places that derive a short name and are run again:*

- `fastchess.sh` `head_sha`, `fastchess.sh` `ref_sha`, `fastchess.sh` `cand_sha` and `fastchess.sh` `ref_cache_ok`
  (its `at`).
  Today each is eight digits. The cache directory is `.ref-builds/<eight>`, the PGN names are
  `cand-<eight>`/`ref-<eight>`, and the banner prints eight.
  **A `REF=<seven digits>` run today plays a fresh build, not the cached one.** `fastchess.sh` `ref_sha` turns
  `REF=1680439` into `16804395`, and `build_ref` looks for `.ref-builds/16804395/build/src/chesso`. That path does not exist: the main
  tree holds `.ref-builds/1680439`, `7214ce5` and `81db9a3`, listed. So it runs `git worktree add` and builds,
  stamped `16804395`. The code is the right commit's; the bytes are not the bytes a record holds. The rev-parse
  outputs and the directory listing were run; the path through `build_ref` was read.
- `rating.sh` `head_sha`: eight digits. Its identity check (`rating.sh` `cand_sha` against `head_sha`) compares by
  prefix, so it passes, and the PGN and report name `chesso-<eight>`.
- `cmake/build_info.cmake` `head_sha`: the engine's `id name Chesso <sha> <arch>` now carries eight digits.
  `tests/test_uci_surface.cpp` `has_id_name_form` accepts `[0-9a-f]{7,}`, so it passes. Every binary built from
  `2f874677` on differs, by the stamp alone, from a build of the same commit made under seven.
- `tools/gate.sh` `parent_sha` (`--build-parent`): the parent is cached as `.ref-builds/<eight>` and built afresh
  once. The identity check after it resolves the stamp to a full sha, so it passes.
- `tools/ledger.py` `read_commits` (`%h`): used in messages and in a row's `origin`. Rows are keyed by the full sha
  (`%H`) and the stamp by `tools/ledger.py` `STAMP_SHA`, which is 7.
- `adocs/data/S126_boundary.sh` and `adocs/data/S374_near_drift.sh` (S374) export `core.abbrev=7`, so they find the
  2026-12-01 builds.
- 85 scripts under `adocs/data/` derive a short name with `rev-parse --short` or `%h`, almost all in banners and
  labels: `git grep -l -E 'rev-parse --short|%h' 93889755 -- 'adocs/data/*.sh' 'adocs/data/*.py' | wc -l` prints
  85 (the six that match `%h` and not `rev-parse --short` use it as a git log format); at `0dca1a57`, with
  S374's three scripts, it prints 88. The ones an open step names are `S083_sprt.sh`, `S122_sprt.sh`,
  `S126_refit.sh`, `S126_sprt.sh` (S126), `S099_sprt.sh` (S385), `S102_census.sh`, `S124_screen.sh` (S102),
  `S152_reading.sh` (S371), `S199_drift.sh`, `S267_reading.sh` (S374), `S266_census.sh` (S266) and
  `S358_archive_table.py` (S424, S432, S435, S438, S439).
  Of these, `S199_drift.sh` and `S267_reading.sh` hold a reference by name:
  - `S199_drift.sh` passes `REF=f548ff4`, which plays a fresh `.ref-builds/f548ff4f`.
  - `adocs/data/S267_reading.sh` `ref_sha256` (its drift and ltc branch, which loops over both sides) checks and
    holds `.ref-builds/1680439` (its literal `ref`) and `.ref-builds/<HEAD, eight>`. `fastchess.sh` then plays a fresh `.ref-builds/16804395`, which nothing held. Its
    `banner` stage would then refuse `^reference  1680439  2026-09-26$` after the run has started.

*Places that parse or compare a short name:*

- `tools/gate.sh` `shape` and `tools/gate.sh` `results_line`, DEC-220's block. The SPRT line's `shape` takes
  `[0-9a-f]{7,40}`. The `results_line` check requires `Results of cand-<block's cand> vs ref-<block's ref>` in the
  log, compared exactly. **A correct verdict commit for
  an SPRT played today passes `tools/gate.sh`:** `fastchess.sh` writes the eight-digit names into the log, the block
  copies them, the shape accepts eight, and the equality holds. The `+<hex>` of a working-tree candidate is the
  diff's blob id at fixed length, unaffected. Read, not run.
- `tools/gate.sh` `re_stamp`, the ledger stamp `([0-9a-f]{7})`, exactly seven. `tools/ledger.py` writes it at the
  fixed `STAMP_SHA = 7`, so the two agree at any repository size. Unaffected.
- `tools/ledger.py` `BLOCK_RE` takes `{7,40}`. Its `tools/ledger.py` `verdict_key` (built in `parse_block` from the
  block's `cand` and `ref` strings) drops a verdict carried a second time only when the two strings are equal. The same verdict re-carried with an
  eight-digit spelling of a seven-digit original would be counted twice. No test covers it.
- `adocs/data/S199_drift.py` `check`: `--check` differences two rows only when their `ref` strings are equal. A
  drift row taken by plain `fastchess.sh` today reads `16804395` beside the series' `1680439` and is not
  differenced. `adocs/data/S199_drift.py` `append` compares against `PIN`, `'f548ff4'`, and only warns.
- `adocs/data/S267_gauntlet_reading.py` `CANDIDATE` takes `chesso-[0-9a-f]{7,40}`. Unaffected.
- `fastchess.sh` `check_identity` compares the stamp to the label by prefix. Unaffected.
- Tests: `tests/test_ledger.py` slices its fixture shas at `[:7]` (`tests/test_ledger.py` `commit_row`,
  `tests/test_ledger.py` `test_a_short_sha_is_refused`, `tests/test_ledger.py`
  `test_each_commit_prints_the_ledger_as_it_stood_there`, `tests/test_ledger.py`
  `test_a_commit_whose_tree_lacks_a_file_is_refused_by_name` and others), and `tests/test_gate_script.sh` case 43
  plants a seven-digit collision (`tests/test_gate_script.sh` `nonce_x7`, from `adocs/data/S350_prefix_pair.py`). Both run in
  sandbox repositories with few objects, where `--short` still prints seven, so they pass and do not cover eight.
  `tests/test_mutation_check.py` `test_the_header_names_the_fixture_sha_and_what_dirties_it` takes `{7,}`. No
  golden under `tests/` holds a short sha of this repository, apart from shas cited in comments and one fixed path
  (`tests/test_s380_stage.py` `CLAIM_BIN`).

**What it costs today.**

- Each `REF` run rebuilds its reference once into a new directory.
- No recorded sha256 of a build made before 2026-12-10 can be held by a plain `fastchess.sh` run. S374's points
  work around this.
- Drift rows taken without the workaround stop differencing against the series.
- A verdict re-carried with the other spelling would count twice in the ledger.
- No figure a run prints is wrong, and the code each side plays is the commit it names.

## Class (BUGS as DEC-171 scopes it)

**A filler, not a stop.** It is not reachable in ordinary play. On the UCI surface the stamp is longer, which UCI
and `test_uci_surface` allow. It does not move a reported score, move or line: each side plays its named commit's
code, and every figure is computed as before. What it breaks are holds by recorded bytes, cache reuse, the drift
series' differencing and the ledger's deduplication. So it is scheduled behind the next strength step, closed by
the block boundary it sits in, and named by id in the pre-registration of every run taken while it is open.

## Choices left open (DEC-265)

*Not put to the owner.* The coordinator takes the recommendation below at the step's start -- seven digits asked
for explicitly wherever the harness derives a name, under the harness batch's one A/A, and the ledger's
`verdict_key` compared by prefix -- unless the owner rules otherwise. The alternatives and their costs stay here for
that ruling. The fix can restore the old spelling in the harness, teach the tools to accept both, or do both. They
differ in whether the binaries and argv a match plays change, which decides whether DEC-143's A/A is owed.

- **A. The harness asks for seven explicitly** wherever it derives a name: `git rev-parse --short=7` (git still
  answers longer when seven is ambiguous) at `fastchess.sh` `head_sha`, `fastchess.sh` `ref_sha`, `fastchess.sh`
  `cand_sha`, `fastchess.sh` `ref_cache_ok`, `rating.sh` `head_sha`, `cmake/build_info.cmake` `head_sha` and
  `tools/gate.sh` `parent_sha`.
  - It restores the cached directories (`.ref-builds/1680439`, `81db9a3`, `7214ce5`), every recorded sha256 of a
    build of those commits, and the drift series' `ref` spelling, with no change under `adocs/data/`.
  - It changes the argv (`name=cand-<seven>`) and the bytes of every binary built after it (the stamp), so it
    owes DEC-143's A/A: part II's harness batch, under its one A/A.
  - Cost: seven lines and the tests of (1). Risk: none known beyond the stamp; `test_uci_surface` already accepts
    both spellings.
- **B. The tools accept any length of seven or more and compare by prefix:** `tools/ledger.py`'s `verdict_key`,
  and a new drift reader beside `S199_drift.py`, since that file is not edited.
  - It changes no argv and no binary, so no A/A is owed.
  - The cache misses and the lost holds stay. Every reference is rebuilt once under eight digits, and no build
    recorded before 2026-12-10 can be held again by `fastchess.sh`.
  - Cost: a few lines and a new reader.
- **C. Both.** A's restoration, and B's tolerance against the next growth (eight to nine digits comes past 2^16
  objects). Cost: A's plus B's. It owes the A/A by A.

**Recommendation: A, with B's one-line `verdict_key` change.** A puts everything back to the spelling every record
uses, and the harness batch's A/A covers it at no extra machine cost. The ledger change closes the one place where
a mixed spelling could count a verdict twice. It does not need to land before the next `REF` run: no run measures
anything wrong meanwhile, and S374's scripts hold their references under `core.abbrev=7`. It goes in the harness
batch (`adocs/plan.md`, "The harness batch"), after S374's points.

## Work

2026-12-17, 15:19 to 15:45, on `d2cdeccc` in `chesso-s451`. Text and stub runs only: no engine built, no ctest,
no match. Each script test run by hand at `nice -n 10`, one at a time, through a runner that refuses to start
beside a `test_s380_stage.py`.

**The change.** `git rev-parse --short=7` at `fastchess.sh` `head_sha`, `ref_sha`, `cand_sha` and `ref_cache_ok`'s
`at`, `rating.sh` `head_sha`, `cmake/build_info.cmake` `head_sha` and `tools/gate.sh` `parent_sha`. Git still
answers longer where seven is ambiguous; every comparison then sees the same longer name. `tools/ledger.py`
`drop_repeated_verdicts` drops a row whose `verdict_key` is `same_verdict` as an earlier one: one log, one diff, and
each side's sha equal to the other's or a prefix of it, so two eight-digit shas alike in seven stay two verdicts.

**The inventory again**, `git grep` over the root scripts, `cmake/`, `tools/` and `tests/` at `d2cdeccc`. The
derivation sites are the step's, at new line numbers. New against it:

- `tools/mutation_check.py` `fixture_state` takes `rev-parse --short HEAD`; it was there at `93889755` too and the
  inventory missed it. Left: it is a label in the report's header, compared with nothing, and
  `tests/test_mutation_check.py` takes `{7,}`.
- S363's record: `fastchess.sh` `record` writes `run tag <tag> cand <name> ref ref-<sha>` once at launch, and a
  resume takes the names from it (`recorded run`) and from `config.json`; `check_state` and `pgn_pairs` compare them
  with the PGN. Nothing re-derives a name, so a record written at eight still reads. A run stopped before S451 is
  not resumed by the new script at all: the resume holds the script's sha256 (DEC-362 (2)) and refuses.
- S356 `check_identity` compares stamp and label by prefix and refuses a stamp under 7; a binary stamped at eight
  plays under a seven label. Its comment now names `--short=7`.
- S361 `ref_cache_ok` adds the compiler checks after `at`; S355's list check names no commit. S456 and S393 touched
  no site: S456 moved `tests/test_ledger.py` `WorkingTreeDiff`'s cleanup, S393 added UCI refusal lines.

**Left, with the reason.** `tools/ledger.py` `read_commits`'s `%h`: messages and a row's `origin` only, rows keyed by
`%H`. `tools/gate.sh` `shape` and `results_line`: `{7,40}`, and the block is held to the names its log carries,
eight included (case 75). `tools/gate.sh` `re_stamp` and `tools/ledger.py` `STAMP_SHA`: seven already.
`tools/ledger.py` `BLOCK_RE`: `{7,40}`. `fastchess.sh` `check_identity`: prefix. The tests' sandboxes derive names
with plain `--short` over a few objects, where it prints seven; `tests/test_ledger.py`'s `[:7]` fixtures,
`tests/test_gate_script.sh` case 43 and `tests/test_uci_surface.cpp` `has_id_name_form` are unaffected. Under
`adocs/data/`, nothing is edited (excludes): with the harness at seven, `S199_drift.sh`'s `REF=f548ff4` and
`S267_reading.sh`'s `1680439` name `.ref-builds/<seven>` again, and the `ref` an `S199_drift.py` row reads off
the banner is seven again, so `--check` differences it against the series.

**What the step claimed about the cached builds, corrected.** "It restores the cached directories ... every
recorded sha256 of a build of those commits" is not true on this tree. Since S361 `ref_cache_ok` clears a cached
reference whose cache names a compiler and holds no `chesso_cxx_version.txt`, or one whose line differs.
`.ref-builds/0dca1a5`, `1680439`, `7214ce5` and `81db9a3` in the main checkout name `/usr/bin/c++` and hold no such
file, read 2026-12-17; the machine's `g++` answers `13.3.0-6ubuntu2~24.04.2`. So `REF=1680439` now finds
`.ref-builds/1680439`, clears it and builds afresh there. A restores the names and the cache key from now on, not
the recorded bytes. Holding a recorded reference by its bytes is S453's question.

**A directory cached under eight digits**, as a run of 2026-12-10 to S451 left one: `build_ref` is asked only for
the seven-digit name, so `.ref-builds/<eight>` is never looked at. It is neither played nor cleared, and stays a
registered worktree; the reference is built under seven beside it. Case 54's third run shows it. Were
`ref_cache_ok` ever handed one, its `at` would read seven and it would be cleared.

**Tests.** `tests/test_fastchess_script.sh` case 54, `builds` part: a sandbox at `core.abbrev=8`, the precondition
that `--short` prints eight beside seven; `REF=<seven>` plays the cached `.ref-builds/<seven>` unbuilt, named
`cand-<seven>` and `ref-<seven>`; `CAND=<eight> REF=<eight>` plays both seven-digit caches, named by seven; a cache
under eight only is left whole and the reference built under seven. `tests/test_build_info_freshness.sh` case 7,
the fifth argument `fastchess.sh` (`tests/CMakeLists.txt` passes it): at `core.abbrev=8` the stamp is seven, and
equals what `fastchess.sh`'s `head_sha` command prints in the sandbox. `tests/test_gate_script.sh` case 75, `base`
part: a whole block at eight digits over a log naming its sides so passes. `tests/test_ledger.py`
`test_a_verdict_carried_again_at_eight_digits_is_one_row`: a block at eight parses, a verdict re-carried at eight is
one row, one with a diff token is another, and two eight-digit shas alike in seven are two.

**Red on `d2cdeccc`'s scripts**: case 54, 3 `FAIL` lines, "Building reference <eight>" in the first run's output;
case 7, 1 `FAIL`, the stamp eight; the ledger test, `db1b6fa` kept as a second row. Case 75 green on the old gate
too, as the inventory read: it guards the shape. **Green**: the four `fastchess` parts, 54 properties; case 7;
`tests/test_ledger.py` whole; `tests/test_gate_script.sh` `all` but cases 64 and 72's SIGINT checks, whose
precondition reads SIGINT ignored under the runner's background start, then the `tree` and `stops` parts green with
SIGINT restored to its default; `tests/test_rating_script.sh`, `tests/test_audit_fastchess_candidate.sh`,
`tests/test_audit_gate_script.sh`.

**Mutants**, each killed: M1 `ref_sha` back to `--short` (case 54, 3 `FAIL`); M2 `ref_cache_ok`'s `at` back to
`--short` (case 54, 2 `FAIL`); M3 the stamp back to `--short` (case 7, 2 `FAIL`); M4 `same_verdict` cut at seven
(the ledger test); M5 the gate's SPRT shape at `{7}` (case 75).

**The command line.** One sandbox at `core.abbrev=8`, `REF=<seven>`, `SRAND=424242`, the old and the new script:
the argv differs in `name=cand-<eight>` to `name=cand-<seven>` and `name=ref-<eight>` to `name=ref-<seven>` and
nothing else; the old one also built its reference. The stamp of every binary built after this changes with it.
Both owe DEC-143's A/A, taken once for part II's harness batch.

Size: `fastchess.sh` +12 -7, `rating.sh` +1 -1, `cmake/build_info.cmake` +6 -1, `tools/gate.sh` +2 -1,
`tools/ledger.py` +18 -4; tests +171 -8.
