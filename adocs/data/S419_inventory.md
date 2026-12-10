# S419: the documents and the data, an inventory and the clean-up's plan

Read on 2026-12-10 at `2f87467` (the commit S419's branch starts at), by the scripts beside this file; nothing
was edited, moved or deleted outside the files S419 adds. The analysis of 2026-12-10, read by three readers at
`2fb871b` and kept outside the tree, was the starting material; every count below is this file's own, and a count
that differs from the analysis is listed in section 7.

| script | what it reads | its output here |
|---|---|---|
| `S419_documents.py` | the documents and the plan directories at a commit, through git | `S419_documents.txt` |
| `S419_documents.py --sample 5 20261210` | a seeded sample of checkable statements | `S419_sample.txt` |
| `S419_data.py --tsv S419_data_files.tsv` | `adocs/data/` at a commit, and every tracked text and commit message that names its files | `S419_data_reading.txt`, `S419_data_files.tsv` |
| `S419_disk.py` | the run directory `.tuning/`, the worktrees, the untracked builds and books, the owner's archive; S358's committed reading for each entry's status; S358's record rules over a clean clone at `2f87467` | `S419_disk.txt` |
| `S419_disk.py --check` | the entries a file names by S358's rules | in the step's checks |
| `S419_questions.py` | the blocks of `adocs/status.md` that ask the owner, against DEC-406 to DEC-421 | `S419_questions.txt` |

Commands, from the checkout's root (`TUNING` is the main checkout's `.tuning/`, `ARCHIVE` the owner's folder,
`CLONE` a clean clone at the commit; the archive's path is machine-local and is written nowhere here):

```
python3 -I -B adocs/data/S419_documents.py > adocs/data/S419_documents.txt
python3 -I -B adocs/data/S419_documents.py --sample 5 20261210 > adocs/data/S419_sample.txt
python3 -I -B adocs/data/S419_data.py --tsv adocs/data/S419_data_files.tsv > adocs/data/S419_data_reading.txt
python3 -I -B adocs/data/S419_disk.py --repo MAIN --tuning TUNING --archive ARCHIVE \
    --table adocs/data/S358_archive_table.txt --records CLONE --listing <scratch> > adocs/data/S419_disk.txt
python3 -I -B adocs/data/S419_questions.py > adocs/data/S419_questions.txt
```

**What these files name in the run directory.** S358's archive table reads a tracked file that names an entry of
`.tuning/` as a record of it, a step file in `plan_todo/` or `plan_current/` that names one as holding it open, and
a file beside a script with the script's stem as that script's read, which holds the entry. So no file S419 adds
names an entry, with one exception, by `S419_disk.py --check` against today's 2364 entries: the data listing
(`S419_data_files.tsv`, and five of its names in `S419_data_reading.txt`) names 23 entries under `coord/` whose
names are also names of files under `adocs/data/`, all 23 already named by `adocs/data/README.md` at `2f87467`;
neither file carries a script's stem. The per-entry rows of `.tuning/` stay in the step's scratch.

## 1. The documents

### Size, history and repetition

From `S419_documents.txt`. *id lines* name a step or a decision; *since lines* hold `since`, `until`, `before`
or `after` followed by an id or a date; *shared lines* lie in a run of ten words found verbatim in another of
these documents (`decisions.md` not compared); *run paths* are distinct `.tuning/<path>` strings, and *entries*
the entries of today's `.tuning/` the file names by S358's rules (`S419_disk.py --check` over the clone).

| document | bytes | lines | id lines | since lines | shared lines | run paths | entries |
|---|---:|---:|---:|---:|---:|---:|---:|
| `DEV_MANUAL.md` | 733475 | 10054 | 1584 | 346 | 268 | 62 | 40 |
| `MANUAL.md` | 70015 | 752 | 102 | 53 | 45 | 0 | 0 |
| `TOOLCHAIN.md` | 30355 | 705 | 33 | 3 | 36 | 0 | 0 |
| `AGENTS.md` | 19570 | 323 | 41 | 2 | 37 | 0 | 0 |
| `CLAUDE.md` | 13374 | 257 | 24 | 0 | 37 | 0 | 0 |
| `adocs/status.md` | 279038 | 2653 | 1012 | 50 | 72 | 91 | not read |
| `adocs/plan.md` | 64836 | 582 | 324 | 34 | 32 | 1 | not read |
| `adocs/specs.md` | 199732 | 998 | 245 | 66 | 112 | 0 | 11 |
| `adocs/decisions.md` | 1502871 | 19974 | 4577 | 209 | - | 39 | not read |

S358's table reads `status.md`, `plan.md` and `decisions.md` as no record (`EXCLUDE`), so what they name moves
nothing in it. The longest sections: `DEV_MANUAL.md`'s "Test" 3554 lines, "Generate self-play data and fit the
evaluation" 2028, "The gate, `tools/gate.sh`" 1735, "Measure" 1164, "The node signature" 1055, "Play games" 1016;
`specs.md`'s "Behaviour" 548 and "Open items" 122; `MANUAL.md`'s "Commands" 340 and "Options" 227.

### Who reads each, by rule and by tool

The rule phrases are found in the rule files at `2f87467` (`S419_documents.txt`, "The rule that sends a reader
there"). The tools and tests are every file under `tests/` and `tools/` whose text names the document, with its
naming lines and how many are comment lines; what each needs was read in the file named.

| document | the rule that sends a reader there | what reads its text, and what it needs |
|---|---|---|
| `adocs/status.md` | `AGENTS.md` Orient (1): "last done, in progress, next, blocked, parked", read first every session; "rewrite by hand at the end of any turn that changed plan state"; Parked "carried forward, pruned only deliberately" | no test or tool reads its text: `tests/test_audit_fastchess_candidate.sh` writes a file of that name in its own sandbox; `tools/gate_extra.sh` says in a comment that the last `GATE-EXTRA-DONE` is recorded there |
| `adocs/plan.md` | Orient (2): what is being built and the ordered open steps | `tools/gate.sh` `stamp_check` holds "Where chesso stands" and "What this costs" to `tools/ledger.py`'s stamp, and the ledger table to its output; `tools/plan_prose_check.py` `--prose` (no done step described as pending) and `--params`; `tests/test_gate_script.sh` (40 lines, 18 comment) |
| `adocs/specs.md` | Orient: "Read whole before changing behaviour"; "a behaviour change updates `specs.md`" | `tools/plan_prose_check.py` `--params` (NEAR forms and `PARAM_PHRASES`, keyed on wording); `tools/mutation_check.py` (one line, code); `tests/test_mutation_check.py` (3 lines, none comment) and `tests/test_gate_script.sh` (2, 1 comment) name it on code lines as their sandboxes' fixtures; the other six files on comment lines only |
| `adocs/decisions.md` | Orient: "Never read whole: grep the index by id or topic"; "Index on top, newest entry last, ids never reused" | nothing under `tests/` or `tools/`; under `adocs/data/`, `S122_screen.py` `decision_names` reads it from `HEAD` by `## DEC-n`, and S358's table excludes it as a record |
| `adocs/plan_done/` | The plan: "is history: never edit, rewrite, or delete anything in it" | `tools/plan_prose_check.py` `state` lists the three directories; S385's provenance rule `adocs/plan_done/S[0-9][0-9][0-9]_*.md` and four rows pinned by sha256; S358's table reads done files as records |
| `adocs/plan_todo/`, `adocs/plan_current/` | The plan's table: agreed, not started; in progress | `--citations`, `--touches`, `--params` over every file; `tools/gate.sh`'s flag rule classes |
| `adocs/audit/` | Review and audit: "Reports are evidence: never overwrite one" | comments in four tests and `tools/mutation_check.py` (one line) |
| `DEV_MANUAL.md` | DOCS: the developer-facing document, "checked at every step completion" | `--gate` (the TESTS command fenced once, byte-equal with `AGENTS.md`'s); `--params`; `tools/gate.sh` (9 lines, 4 comment: its messages name sections, "Build" among them); 20 more files cite its sections in comments |
| `MANUAL.md` | DOCS; SURFACE: "refresh it only after `specs.md` and `MANUAL.md` describe the change" | `tests/test_uci_surface.cpp` (36 lines, 22 comment): every command and option named in backticks, a line starting `info score `, each refusal line, `POSITION_MAX_PLIES`' value three times; `--params` `TABLE` reads the option table's three numbers |
| `TOOLCHAIN.md` | `CLAUDE.md`: "Read `TOOLCHAIN.md`'s "The chess oracle, and the one way to ask it that lies"" | comments in five files, one message in `tools/search_bench.py` |
| `AGENTS.md` | `CLAUDE.md` line 1, `@AGENTS.md` | `--gate` reads the TESTS bullet; `tools/timer_race_stress.py` (one line); comments |
| `CLAUDE.md` | `AGENTS.md`: "Claude Code entry point" | comments in eight files; one line each in `tools/analyse_game.py` and its test |

### Duplicated, stale, history: what the counts and the sample show

- **`status.md` is a log.** 79 dated sections; the newest is 12 lines, the 78 older ones 2361 lines, the Parked
  block 271 lines. Parked holds 23 items, 12 of them struck through; of the other 11 the text of two says
  discharged (the MacBook handover of 2026-08-23, S024's gitignored evidence) and one ("NNUE is deferred and S029
  is parked, DEC-054") is overtaken by DEC-384. 80 blocks ask the owner something, in 40 sections
  (`S419_questions.txt`).
- **`decisions.md` has no index.** 416 entries, DEC-001 to DEC-421, DEC-336 to DEC-340 absent; no `| DEC-` row
  before the first entry, where the rule says "Index on top". Entry length median 43 lines, deciles 20 to 79,
  longest 201. Marks: the VOID table's 12 rows and five `**VOID` banners (DEC-046, 073, 188, 280, 377); 36 entries
  carry a tight amend or supersede phrase; 179 of the 204 headings that name a step name only steps that are done
  or have no file. The 16 entries from DEC-406 on carry no `Context:` and no `Rejected:` field. December's ten
  days: 58 entries, 2284 lines.
- **The plan directories.** `plan_done/` 347 files, 8711436 bytes, 117164 lines; 39 files over 50000 bytes hold
  3624396 of the bytes. `plan_todo/` 57 files, `plan_current/` 2. 406 of the ids S001 to S431 have a file; 25 do
  not (S019, S026, S031, S056 to S061, S063, S079 to S081, S086, S090, S092, S096, S128, S314 to S318, S398,
  S399), and `git log -S'S399'` finds no commit.
- **`adocs/audit/`**: 21 reports; `Status:` lines read closed 185, planned 13, accepted 7, open 7, and the 7
  open lines are each a report's template example (`### <report>-F01 ... short title`).
- **The manuals.** The repetition counts are in the table above. The stale share comes from the sample below.

### The sample: 30 statements against the code

`S419_documents.py --sample 5 20261210`: of each of `DEV_MANUAL.md`, `MANUAL.md`, `TOOLCHAIN.md`, `AGENTS.md`,
`CLAUDE.md` and `specs.md`, five lines outside fences holding a backticked option, a backticked path or the word
`default`, drawn by `random.Random(20261210)` in that order (`S419_sample.txt`). Each was read in its paragraph
and checked against the code or the machine at `2f87467`.

| line | statement | checked against | verdict |
|---|---|---|---|
| `DEV_MANUAL.md:3049` | both bench lines are checked against the signature pattern | `tools/gate_extra.sh` `signature_or_fail` called for the sanitizer and the Release line | true, with a history clause |
| `DEV_MANUAL.md:3844` | `build/tools/mate_trace` with `--fen`, `--moves`, `--start`, `--stride`, `--warm`, `--final`, `--line`, `--needed` | `tools/CMakeLists.txt` target `mate_trace`; `tools/mate_trace.cpp` parses each flag | true |
| `DEV_MANUAL.md:6515` | a throughput table, 2026-09-08 and 2026-09-12 | dated readings | history |
| `DEV_MANUAL.md:6770` | no `--watch` primitive; `fastchess.sh` prints its markers itself | `fastchess.sh` prints `SPRT-RUN-DONE` and `SPRT-RUN-FAILED` | true |
| `DEV_MANUAL.md:7565` | `--verify` refuses a path out of `.tuning/` or through a symlink with exit 2 | `S358_archive_table.py` `unit_name`, `parser.error` | true |
| `MANUAL.md:58` | `<arch>` is one of four, "the same four `build_release.sh` takes" | `build_release.sh` takes `bmi2`, `avx2`, `portable`, `all` and refuses `native` with exit 2 | **false** |
| `MANUAL.md:80` | option names and check values are not case sensitive | `src/chesso.cpp` lower-cases with `std::tolower` | true, with a history clause |
| `MANUAL.md:272` | `ProbCutMargin` 87, 0 to 2000 | `src/search_params.hpp` `X(PROBCUT_MARGIN, "ProbCutMargin", 87, 0, 2000)` | true, with a history clause |
| `MANUAL.md:302` | what `ucinewgame` resets | `src/chesso.cpp` `reset_for_new_game` | true |
| `MANUAL.md:596` | the signature at the default 16 MB; `Threads` 1 to 1 | `TT_DEFAULT_MB` 16; `option name Threads type spin default 1 min 1 max 1` | true |
| `TOOLCHAIN.md:81` | `clang++-22` prints "Ubuntu clang version 22.1.8" | `clang++-22 --version` | true |
| `TOOLCHAIN.md:90` | `cmake version 3.28.3`, ninja `1.11.1` | `cmake --version`, `ninja --version` | true |
| `TOOLCHAIN.md:95` | `sgambetto` answers nothing to `--version` | the binary exists; not run, it is an engine | not checked |
| `TOOLCHAIN.md:500` | the oracle section's paths are the workstation's | `/usr/games/stockfish` and `~/.venv/chess/bin/python` exist | true |
| `TOOLCHAIN.md:637` | `SANITIZER` is ASan plus UBSan and `build-sanitize` is that tree | `CMakeLists.txt` `option(SANITIZER ...)`, `tools/gate_extra.sh` configures `build-sanitize` | true |
| `AGENTS.md:24` | `specs.md`, "Read whole before changing behaviour" | a rule | rule |
| `AGENTS.md:45` | `adocs/plan_current/` is in progress | the directory exists and holds two steps | true |
| `AGENTS.md:127` | `fastchess.sh` and `rating.sh` default `OUT` under `.tuning/` | `outdir="${OUT:-$repo/.tuning/...}"` in both | true |
| `AGENTS.md:209` | the coordinator owns the shared documents | a rule | rule |
| `AGENTS.md:244` | `fastchess.sh` defaults to every core | `all_cores` from `hw.physicalcpu` or `nproc` | true |
| `CLAUDE.md:5` | `AGENTS.md` above is the workflow | `CLAUDE.md` starts with `@AGENTS.md` | true |
| `CLAUDE.md:174` | `tools/analyse_game.py` | exists | true |
| `CLAUDE.md:179` | `TOOLCHAIN.md`'s oracle section | the heading exists | true |
| `CLAUDE.md:251` | `adocs/specs.md` holds current state | exists | true |
| `CLAUDE.md:253` | done steps are `adocs/plan_done/S0nn_*.md` | ids run to S431 | **false** (minor) |
| `specs.md:330` | the test case "the uci reply carries the identification a GUI needs" | `tests/test_uci_surface.cpp` holds it | true, with a history clause |
| `specs.md:391` | a bare FEN searched cold cost +21.8 to +26.8 % nodes; harness play unchanged | measurements of 2026-10-08 and S271 | history |
| `specs.md:562` | `OwnBook` default false, `Book File` default `<embedded>`, `Best Book Move` default false | `src/chesso.cpp` option lines, `BOOK_FILE_EMBEDDED` | true, with a history clause |
| `specs.md:597` | the book is `src/openings.bin`, included by `.incbin` from `src/openings_embedded.S` | both files; `.incbin STRINGIFY(CHESSO_BOOK_PATH)` | true |
| `specs.md:722` | `build_release.sh` trains on 400 positions stratified by `game_phase()` | 16 per phase over 25 phases, `PGO_PER_PHASE` default 16 | true |

Tally: 23 true (5 of them with a history clause), **2 false** (`MANUAL.md:58`, `CLAUDE.md:253`), 2 dated readings,
2 rules, 1 not checked. Of the 27 statements a check could reach, 2 are false (7 %); with 27 draws the 95 %
interval runs from about 1 % to about 24 %, so the sample bounds the stale share loosely.

The analysis hand-picked 31 checkable statements and found 7 false; each was read again at `2f87467` and each is
still false. They are S433's list, but for item 5, which sits in `specs.md`'s "Open items" that S386 brings to
DEC-394, and items 1, 6 and 7, which are in the rule files and go to S437's diff:

1. `CLAUDE.md`: the piece-square tables "have since been fitted ... (S028, 1490839 quiet positions from 20000
   games)"; `src/eval_tables.hpp` says they are S083's curve 0 candidate, over 6226944 qs-leaf rows.
2. `DEV_MANUAL.md`: "That fit is the one in `eval_tables.hpp` today: 1490839 positions" (now at line 9997).
3. `DEV_MANUAL.md`: "**One fast test needs python-chess**: `test_bare_fen_relay`"; `tests/CMakeLists.txt` passes
   `${CHESSO_CHESS_PYTHON}` to `test_s379_oracle` and `test_s379_classify` too, both labelled `fast`.
4. `MANUAL.md`: `native` among the four arches `build_release.sh` takes (the sample's `MANUAL.md:58`).
5. `specs.md`: "where parallel search sits among the three is the owner's and is asked"; DEC-392 (5) placed it in
   phase three.
6. `AGENTS.md` TESTS: "`-j8`, the core count of the machine `.moltke.local.md` describes"; on the workstation that
   file says 6 cores and 12 threads.
7. `CLAUDE.md`: `adocs/plan_done/S0nn_*.md` (the sample's `CLAUDE.md:253`).

## 2. The tracked data

`S419_data_reading.txt`, per file in `S419_data_files.tsv`. `adocs/data/` at `2f87467`, `README.md` apart: 1292
files, 257713985 bytes, 187 name prefixes.

| kind | files | bytes |
|---|---:|---:|
| log | 162 | 130373216 |
| pgn | 16 | 60099653 |
| reading (`.txt`, `.md`) | 491 | 52115490 |
| script | 410 | 5949633 |
| table | 100 | 4288334 |
| diff | 45 | 3884703 |
| source copy | 67 | 1002716 |
| other | 1 | 240 |

By size: 736 files under 10 kB (3.1 MB); 425 of 10 to 100 kB (11.5 MB); 73 of 100 kB to 1 MB (26.2 MB); **58 of
1 MB and over, 217.0 MB**. Largest prefixes: S087 11 files 43.9 MB, S088 7 files 20.7 MB, S124 80 files 10.8 MB.
Largest files: `S087_rated2_report.txt` 18.9 MB and `S087_rated1_report.txt` 15.9 MB, then four PGNs and SPRT
logs of 6 to 10 MB.

**Who names each file**, the first class that applies (the rules are in `S419_data.py`'s docstring: a name is a
whole `/`-separated part of a token, markdown emphasis taken off first, a pattern only when it holds a step id, the
file's README row not counted):

| class | files | bytes |
|---|---:|---:|
| read by a test, the gate or a tool: named on a code line of `tests/`, `tools/`, a `CMakeLists.txt`, a root script or a script the fast suite runs | 123 | 35454645 |
| the same, named only on comment lines (a Python docstring counts as code, so the line above is an upper bound) | 178 | 21252009 |
| named by a live document (the manuals, the rule files, a file directly under `adocs/` but `decisions.md`, a pending step file) | 498 | 110480948 |
| named only by a done step, `decisions.md`, an audit report or a commit message | 462 | 78606610 |
| named only by another file under `adocs/data/` | 24 | 7868539 |
| named by nothing but its index row | 7 | 4051234 |

The seven named by nothing: `2026-09-05_enrichment_pass.md`, `S021_sprt.log`, `S033_rfp_guard_sweep.log`,
`S033_rfp_ply_sweep.log`, `S033_rfp_sweep.log`, `S165_sprt.log`, `S240_rating_run1_INVALID_forfeits.txt`.

The first reading of this table read markdown bold as a glob (`**Since S292**` gave the pattern `S292**`, naming
every S292 file), and 243 files sat one class too high; the fast check found it. `S419_data.py --self-test` now
holds the case, red without the fix. A seeded sample of 20 files across the classes (seed 20261210: 3 read-code,
4 read-comment, 4 live, 4 history, 3 sibling, 2 index-only), each re-classed by its literal namers (`git grep -F`
at `2f87467` and `git log --grep`), agrees on 19. The one that differs shows what the classifier can still get
wrong:

- **A pattern written for another directory.** `S144_*` in `tools/plan_prose_check.py` means
  `adocs/plan_done/S144_*`, yet it names `S144_paths.py` here, which reads `read-code` where its literal namers
  give `live`. 91 files take their class from a step-id pattern alone (live 68, history 20, read-code 2, sibling 1),
  so up to 91 can be one class too high this way.
- **`src/` is no reader class.** A data file named only in a comment under `src/` falls to a lower class; about 70
  names of data files occur in seven files under `src/` (`git grep -F`).
- **Comment or code by the line's first characters.** A Python docstring counts as code; a name in a C++ string
  counts as code.
- **A name inside a longer token** is not read (`S165_sprt.log.xz` would not name `S165_sprt.log`), and a part that
  equals a file's name by coincidence is read as naming it.

The index and the provenance check bind every file here: `S414_index_check.py` requires a README row for every
file and refuses a row that names no file; `S385_provenance.py` pins some files by sha256 and covers the rest by
rules. DEC-409 (6) keeps the tracked data in place, so no step below moves, renames or compresses a file here.

## 3. Apart from the tracked tree

`S419_disk.txt`, read 2026-12-10 20:46. Sizes are du's allocated bytes, GB is 10^9 bytes.

**The run directory, the main checkout's `.tuning/`**: 2364 entries (533 at the top, 1831 under `coord/`),
49.52 GB.

| kind, by name | entries | GB |
|---|---:|---:|
| `s<nnn>` directories (the corpora and pools among them) | 64 | 35.44 |
| under `coord/` | 1831 | 7.92 |
| matches (`sprt`, `aa`, `ltc`, `drift` ...) | 54 | 3.12 |
| loose files at the top | 392 | 1.68 |
| SPSA and fits | 4 | 0.70 |
| ratings and gauntlets | 5 | 0.66 |
| gate and mutation logs | 14 | 0.00 |

| S358's status (its committed reading of 2026-12-06 19:26, joined by name) | entries | GB |
|---|---:|---:|
| hold (a corpus or pool under DEC-372 (4), an open step, a tracked script's read, a link) | 163 | 43.05 |
| archived whole | 277 | 4.39 |
| archived in part | 2 | 0.83 |
| new since that reading | 18 | 0.74 |
| not a run | 1892 | 0.48 |
| open | 12 | 0.02 |

Of the 277 `archived whole`: 13 over 100000000 bytes (1.93 GB, S358's candidates A1 and A2), 78 under `coord/`
(1.56 GB). The 18 new entries are all under `coord/`: the scratch of steps closed or opened since that reading,
the two analyses of 2026-12-10, and two more of the coordinator's.

**What a record names** (S358's own rules over a clean clone at `2f87467`): 17 entries (34.82 GB) are named by an
open step's file, 775 (11.23 GB) by a done step's file, 206 (2.62 GB) by another tracked file only, 2 by commit
messages only, 1364 (0.85 GB) by nothing; of the 277 `archived whole`, 161 are named by a done step and 116 by
another tracked file. Under `coord/` by the state of the step in the name: done 1554 entries 5.32 GB, current 2
1.97 GB, todo 8 0.01 GB, no step id 267 0.62 GB.

**ELF binaries in closed steps' scratch** (`S419_disk.py --elf`, read 2026-12-10 21:29, appended to
`S419_disk.txt`): of the 1554 `coord/` entries whose step is done, 42 hold ELF files, 520 files of 0.70 GB, in
entries of 3.47 GB whole. Joined with the 20:46 statuses and records, 8 of the 42 are neither held nor named by a
record (17 ELF files); 5 are among the 277 `archived whole` (30 ELF files), which plain `--verify` refuses.

**Worktrees** (`git worktree list` of the main checkout; every head is an ancestor of the main `HEAD`):

| worktree | GB | dirty paths |
|---|---:|---:|
| `chesso-s102p1` | 0.55 | 46 |
| `chesso-s102p1b` | 0.58 | 47 |
| `chesso-s126r` (and its reference build `162777c`, 0.30) | 2.76 | 32 |
| `chesso-s351` | 2.51 | 7 |
| `chesso-s419` (this step) | 0.66 | 9 |
| `chesso-s420` | 3.07 | 14 |
| `chesso-s422` | 0.41 | 7 |
| `chesso-s423` | 0.45 | 7 |
| `.ref-builds/1680439`, `7214ce5`, `81db9a3` | 0.19, 0.27, 0.28 | 0 |

**Untracked builds and books in the main checkout**: `build/` 0.11 GB and `build-tune/` 0.12 GB (the gate's);
`build-prof/` 0.21 GB (2026-08-14); `build-release-avx2/`, `-bmi2/`, `-portable/` 0.02, 0.05, 0.02 GB
(2026-08-19). Books: `noob_3moves.epd` (`fastchess.sh`'s default, 0.010 GB), `8moves_v3.pgn` (tracked,
`rating.sh`'s), and two untracked books no default names: `UHO_Lichess_4852_v1.epd` 0.175 GB and
`UHO_4060_v3.epd` 0.016 GB, both pinned by digest in `books/fetch_book.sh`; `tools/spsa_s085.json` names the
second.

**The owner's archive**: 326 files, 162 `.tar.xz`, 163 `.sha256`, 1 other; 1625.1 MB; newest file 2026-12-06
17:56. No sidecar was checked here.

## 4. Each proposal beside the rule it meets and the owner's answer

D1 to D9 are the analysis's proposals; DEC-409 records the owner's answers of 2026-12-10, item by item.

| proposal | the rule it meets | the owner's answer | step |
|---|---|---|---|
| D1 `status.md` becomes the view `AGENTS.md` describes, history dropped, one list of open questions | `AGENTS.md`: `status.md` "rewrite by hand"; Parked "human memory -- carry it forward, prune it only deliberately"; DEC-265 for each question; S358 reads `status.md` as no record | DEC-409 (1): yes, a section per close of at most ten lines, the newest kept | S432 |
| D2 the open questions put to the owner once | QUESTIONS (DEC-265) | done on 2026-12-10, one dialog at a time; DEC-406 to DEC-421 record the answers; what remains is S432's list | none |
| D3 false statements fixed; statements about flags, defaults, paths and commands checked by a script | DOCS (DEC-017): statements traced to the code path; SURFACE; `--params`; `--gate`; the rule files are the owner's | no rule changes; the rule files' share is DEC-409 (3) | S433, S437 |
| D4 `DEV_MANUAL.md` in a newcomer's order, per-step history out | DOCS; `--gate` byte-equal; S358 reads the manual as a record (40 entries); `plan_done/` stays history, its citations into the manual answered by `git show` | DEC-409 (2) | S435 |
| D5 `specs.md` current only; `MANUAL.md` and `TOOLCHAIN.md` without change history | `AGENTS.md`: `specs.md` "holds current state only"; SURFACE; `test_uci_surface`; `--params` | no rule changes; inside DEC-409's "documents are cleaned up" | S436 |
| D6 a generated register of decisions and step ids | `AGENTS.md`: "Index on top"; decisions append-only, ids never reused | DEC-409 (4): yes; `decisions.md` not split | S438 |
| D7 the rule files: wrong statements fixed, each rule once, incidents to their ids, a Linux power check | the rule files are the owner's; a moltke upgrade re-applies the project rules (DEC-109); `--gate` | DEC-409 (3): the three statements, each rule once, incidents to their ids, the diff shown first and landed on his yes; DEC-416 (a), (b), DEC-411 D-d, DEC-408 (6) join it; the Linux power check is not ruled and goes to the diff's second group | S437 |
| D8 rules that keep it clean, one fast test | `AGENTS.md`'s decision format (heading, `Tags:`, `Decision:`, one-line `Why:`) | DEC-409 (4): the short form from DEC-406 on; (1) the ten-line close section; the rule lines go to S437's diff; the manual-paragraph line is not ruled and goes to its second group | S434 |
| D9 the disk | DEC-235 (archive form); DEC-401 (2) a fresh `--verify` before a removal, (4) a removal is the owner's; DEC-414; DEC-392 (6) clean-up after finished work | DEC-409 (7): the 277 removed after one fresh verification, and no other entry (DEC-414: a later removal is a second ruling); the two books and the August builds removed; closed steps' scratch archived, then removed; `git gc` his | S439 |
| not proposed: done steps and audit reports edited | The plan: `plan_done/` is history; Review and audit: reports are evidence | DEC-409 (5): they stay as they are | none |
| the data analyst's: verdict logs compressed, pre-archive PGNs and the S087 consoles to the archive | DATA (DEC-220, DEC-235): the tree takes the log a verdict names; S414's rows; S385's pins | DEC-409 (6): tracked data stays in place | none |
| not proposed: `decisions.md` split, or superseded entries collapsed | append-only; ids never reused | DEC-409 (4): not split | none |

## 5. The plan

Eight steps, S432 to S439, filed in `plan_todo/` with this file (revised after the fast check of 2026-12-10). D2 is not a step: the owner answered the open
questions on 2026-12-10 and DEC-406 to DEC-421 record them; what is left of it is the list S432 carries. All
eight run before S391, so that the phase's record is written from the tree they leave, and none touches `src/`.

| step | what it cuts, merges, moves or regenerates | what proves nothing a verdict names was lost | what it costs the tests and tools |
|---|---|---|---|
| S432 `status.md` a view | cuts the 78 older dated sections and the closed Parked items; one list of open questions; the newest close in at most ten lines | a script lists every `adocs/data/` path, step id and commit sha the dropped text names that no other tracked file names; the list is empty or each item is carried | none read its text; `tools/gate_extra.sh`'s comment asks that the last `GATE-EXTRA-DONE` stay recorded there |
| S433 false statements and a statement check | fixes three false statements of section 1 (the fourth outside the rule files is in `specs.md`'s "Open items", S386's); a script checks every flag, default, path and command statement it can, with a fast test | nothing cut; each fix traced to its code path | one new fast test; `test_uci_surface`, `--params`, `--gate` stay green |
| S434 the rules that keep it clean | a fast test on what a script can size; rule lines drafted for S437; the header of `decisions.md` brought to the short form by the coordinator | nothing cut | one new fast test, which reads `status.md` and `decisions.md` and so becomes their reader |
| S435 `DEV_MANUAL.md` rewritten | per-step history out, each fact once, sections reordered; three or four commits | S358's table of the run directory diffed before and after each commit; `S414_index_check.py` and `S385_provenance.py` exit 0; every `adocs/data/` path the cut text names is still named by another tracked file | `--gate`; `--params` NEAR forms; `tools/gate.sh` messages naming sections; comments in 20 files citing sections |
| S436 `specs.md`, `MANUAL.md`, `TOOLCHAIN.md` | dated readings and change history out | as S435, over the 11 entries `specs.md` names | `test_uci_surface`; `--params` `TABLE` and `PARAM_PHRASES` |
| S437 the rule files | one diff, shown to the owner, landed on his yes: group one the hunks a decision item rules, each citing it; group two the proposals no decision rules (a Linux check beside POWER, the manual-paragraph line), shown apart and landed only on a yes naming each | the rule files name no entry and no data file a verdict needs; the diff is read hunk by hunk | `--gate` (TESTS with `--no-tests=error` in both files in one commit) |
| S438 the register | generates a register of decisions and step ids; moves nothing | `decisions.md` and the step files byte-identical | one script, one fast test failing on a stale register; the coordinator regenerates it at each decision |
| S439 the disk | removes the entries of the owner's 277 (the `archived whole` rows of the committed S358 table at `2f87467`) that the re-derived table still reads archived whole and that pass a fresh `--verify`; lists the rest of the re-derived list for a second ruling; keeps DEC-414's units out by rule; removes the two books and the August builds; archives the closed steps' `coord/` scratch that no record names and nothing holds, from the whole entry, after a manifest of every file, binaries included, and removes an entry only when, directly before the removal, the entry on disk, its manifest and the archive in the owner's folder agree file by file; an entry of a step not closed at that moment, one a process holds open (`lsof +D`), and the coordinator's own scratch of that session are not eligible | the intersection computed by a script from the committed file and the re-derived table; a fresh `--verify` without `--cache` or `--allow-binaries` directly before the 277's removals; the disk, manifest and archive check directly before each scratch removal; each archive's sidecar checked in place; each removal by literal path; S358's table re-derived after, only the removed entries gone | none in the tree; a removed book is fetched again by `books/fetch_book.sh` over the network |

**The order, and why.** S432 first: every session and brief reads `status.md` first, and S434's size test would
be red on today's file. S433 before S435 and S436, so that the rewrites start from true statements and keep the
check that holds them. S434 after S432 and before S435 to S437: its two ruled lines bind the closing routine, its
proposal ("a manual paragraph is rewritten, never appended") guides the rewrites until the owner rules it, and
its lines go into S437's diff. S435 after S423, which writes the
refactor's rule list into `DEV_MANUAL.md`, and while no other step edits that file in the same section; S424 and
S386 also edit it. S436 after S386, which corrects `MANUAL.md`'s known bugs and `specs.md`'s open items, and before
S390, which writes the release notes at the top of `MANUAL.md`. S437 after S433, S434 and S423 (it carries their
lines), and before S391. S438 at any time; before S391, which reads the step files. S439 at any time before S392, whose own
clean-up comes after it: its removal set is fixed by the 277 of a committed reading and its exclusions are read
from `adocs/data/S406_rulings.md`, so it no longer waits for S424 and S425; proposed after S438.

## 6. The questions still open to the owner

Read by hand from `S419_questions.txt`: 80 blocks of `status.md` ask the owner something; 55 name an id a
decision of DEC-406 to DEC-421 also names, 25 do not. Each block was read at its line. What DEC-406 to DEC-421 or
an earlier decision answers leaves the list. What stays, for S432:

1. **The 2026-11-11 question** (`status.md` line 2218): read S267's gate and S152's gauntlet early, or keep the
   written order. No recorded answer. Since then S267 was read (2026-12-01) and S152 closed (2026-12-03).
2. **The 2026-11-13 questions** (lines 1873, 1931 and 1936): does mop-up ship anyway; should part A of S124's
   bisection be replayed for the speed dip DEC-363 kept. No recorded answer to either. S369 read H1 and mop-up
   shipped (the 2026-12-02 10:17 section); DEC-363, the coordinator's on delegation, kept the run.
3. **Of the four asks of 2026-12-01** (line 1690): the network's lane is answered (DEC-378, DEC-384); Stash v21.0
   and the nights were taken by the coordinator on delegation (DEC-377 (3) and (4), DEC-383); **the trainer and its
   dependency** stays the owner's, phase two's first question (DEC-384 (5)). **C6n, the generation's node budget**, stays
   his beside it (DEC-377 (6); `status.md` line 1634, "open, and asked of the owner only when S029 un-parks"). Both:
   phase two, not now.
4. **Measurement capacity, asked 2026-12-01** (lines 1651 and 1806, and a Parked item): DEC-377 (4) queued runs for
   the night on delegation; money or hardware, S347's options B and C, stay the owner's (DEC-377 (6)). No answer.
5. **Still his, none blocking** (line 19): the Mac's session for S403; `git config commit.cleanup` unset on the Mac;
   S413's per-machine instructions and `README.md`'s SSH clone URL; the cause of the I/O pressure of 2026-12-07 to
   2026-12-09.
6. **S415's note** (line 70): the gate-test parts were split to end inside half their limit, an aim no rule
   records. No answer.

Two more come later and are not open yet: the rule files' diff (S437) and the refactor's checkpoint after its
eighth step (DEC-408).

**How C6n was missed, and the second pass.** `S419_questions.py` found its block (line 1634, "no decision in
range"); the hand reading folded it into the trainer, both asked "when S029 un-parks", and `decisions.md` was not
read for clauses that leave something with the owner. The script now lists those clauses too, by its pattern
`LEFT` (a verb such as `stays`, `left`, `put`, `asked`, `is`, up to two words, then `with`, `to`, `of` or `for the
owner`; or `still`, `stays`, `is` ... `the owner's` or `his`): 101 clauses in 77 decisions at `2f87467`. Each was
read at its line against the later decisions. Most are a standing rule ("`README.md` is the owner's", "the
training run is the owner's") or a question a later decision answers (DEC-372 (2) by DEC-378 and DEC-384; DEC-370
by DEC-377 (3) and DEC-383; DEC-394 (9) (a) to (c) by DEC-416; S389's anchors by DEC-415; S129's route and S030 by
DEC-417; a stopping rule by DEC-418; S385's doubtful terms by DEC-411; DEC-385's uncertain branch by DEC-389;
DEC-371 (9)'s 1e-6 ruling by DEC-406).
Besides C6n, the pass finds these still open, each tied to a later moment by DEC-394 (9) (d), and S432's list
carries them as "later, on their trigger":

7. Moving the drift pin, only if S374's first near point passes its check.
8. The bishop-and-knight term, written "with S129 in phase three"; DEC-417 retires S129, and no decision says
   where the term goes now.
9. S127's phase: "not ruled and is not asked now, since no work hangs on it".

DEC-394 (9) (d) also names DEC-371 (9)'s ruling on the 1e-6 recurrence, on an H1 of S126: DEC-406 is the owner's
ruling on it (route 4, and "the pair taken on a column D reads green is his reading of DEC-316"), so it leaves the
list. And it names the transition decision at S392, recorded with his word (DEC-014): a scheduled record, not a
question, so S432 carries it as S392's, not in the list.

## 7. Counts that moved since the analysis

| count | the analysis at `2fb871b` | this file at `2f87467` | why |
|---|---|---|---|
| `DEV_MANUAL.md` lines | 9813 | 10054 | the four commits since, each editing it |
| `adocs/status.md` lines | 2607 | 2653 | the owner's answers of 2026-12-10 |
| decisions | 399, DEC-001 to DEC-404 | 416, DEC-001 to DEC-421 | DEC-405 to DEC-421 |
| decisions marked void | 17 | 17 (12 rows and 5 banners) | none |
| amend or supersede entries | 55 by its pattern | 36 by this file's tighter pattern | the pattern differs |
| `plan_done/` files | 341 | 347 | steps closed since |
| `adocs/data/` files | 1289, 258.3 MB | 1292, 257.7 MB | files added since; the analysis counted `README.md` (0.68 MB) in, this file leaves it out |
| data named by nothing but its index row | 145 (30 by nothing at all) | 7 (and 24 only by a sibling) | this file counts commit messages and any token part as naming; the analysis matched names its own way |
| `.tuning/` | 50.15 GB, 534 top-level entries | 49.52 GB, 533 at the top | runs and scratch since; one entry fewer |
| `archived whole` | 277, 4.39 GB | 277, 4.39 GB | none |
| worktrees beside the repository | 5 (one of 9.1 GB) | 8 | that one was removed, four opened |
| stale statements | 7 of 31 hand-picked | the same 7 still false; 2 of 27 in a seeded sample | a random sample, not a picked one |
