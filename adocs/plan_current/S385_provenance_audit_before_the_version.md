id:         S385
goal:       before the version is cut, every file the tree tracks is traced to this project or to a named third party with its licence, on a table a clean-context reviewer writes, and every gap it finds becomes a step or a recorded decision
accepts:    (1) `adocs/data/S385_provenance.py`, standard-library Python, reads `git ls-files` at a commit it prints and writes `adocs/data/S385_provenance.tsv`: one row per tracked file, or a directory rule that covers files with the rule stated and every file it covers listed by the script; each row names an origin -- written here, generated here by a named script or run, or a third party by name, version, source and licence -- and the decision or record that admits it; the script exits non-zero when a tracked file matches no row or a row matches no file, and that refusal is seen once on a planted tree; (2) these subjects are read by hand and each has its own row, never a rule: `tests/doctest` (the submodule's commit and licence), `tests/third_party/nlohmann` against its own `THIRD_PARTY.md` and the sha256 that file states, `UCI.txt` (the 2006 protocol text: its author, its terms as the file or its source states them, and whether those terms let it sit in an MIT tree), `books/8moves_v3.pgn` (CC0-1.0 as `MANUAL.md` states, traced to its source), the perft and position sets under `tests/assets/` (`talkchess_perft.json` among them), the CCRL list extracts under `adocs/data/` (`S152_ccrl_windows_2026-11-28.tsv`, `S264_ccrl_blitz_band_2026-10-12.tsv`, `S375_ccrl_window_2026-11-28.tsv` and the `rating_*_ccrl_blitz.md` files), `.vscode/`, and `LICENSE`'s holder; (3) every comment in `src/`, `tools/` and `tests/` that names an outside source (a URL, "adapted from", "taken from", another engine by name) is listed by a `git grep` whose command is in this file, and each is read against the COPYING rule: an idea or a published description used (allowed, DEC-014, DEC-221) or text, code or a table taken (a finding); (4) the evaluation constants' lineage: `src/eval_tables.hpp` and the weights in `src/evaluation.cpp` traced to this project's fits and corpora (DEC-105, the tuner's provenance stamp, the fits' records), and no published table a seed (DEC-084 as amended by DEC-105); (5) the reading is a clean-context subagent's, given the commit, this file and the COPYING rule and nothing else; its findings are written in this file, each becoming a step or a recorded decision before S392 starts; nothing is removed, rewritten or relicensed by this step; (6) re-run at the release commit S392 names: a file added or changed since (1)'s commit has a row and the script exits 0
touches:    adocs/data/S385_provenance.py (new), adocs/data/S385_provenance.tsv (new), adocs/plan_todo/S385_provenance_audit_before_the_version.md
excludes:   removing, rewriting or relicensing any file; any `src/` change; reading another engine's source to compare against (DEC-104); deciding whether a third party's terms are adequate, which is the owner's -- the table records what each states, and a doubtful one is a question in DEC-265's form; registering the script in the suite, which would make every later commit that adds a file answer to it and is a decision of its own
decisions:  DEC-014, DEC-016, DEC-084, DEC-104, DEC-105, DEC-221, DEC-265, DEC-392, DEC-394
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator (DEC-185); the clean-context reader accept (5) names, given the commit, this file and the COPYING rule
done:

## Why

The COPYING rule covers the whole tree, and the version is the first time the tree leaves the project as a named
thing. No decision covers `tests/doctest`, `tests/third_party/nlohmann` or `UCI.txt` (found by the close-out's
triage of 2026-12-02 and by `git show a68d02b9:adocs/status.md`'s sections of 2026-12-03); the book's CC0 licence was checked by S146, S219's survey
and the 2026-09-10 audit, and DEC-131 records that every game is a draw and every line 16 plies deep, but no record
states what the games' tags say (corrected by S385's second and third readings: this sentence first said the licence
was nowhere checked, then that nobody had read what the games are); the list extracts under `adocs/data/` are
another site's data kept as evidence. The audit states what each is and who admits it, so that the release notes'
provenance sentence (S390) is a reading and not a belief.

## Order and price

First of the release's steps, because a finding may need a step or the owner's word before the cut, and it needs no
machine: agent work only. Its re-run (6) is seconds at the release commit.

## What was read (2026-12-06, the clean-context reading accept (5) names)

Given: commit `7f54092` (2026-12-06 19:43:51 +0100), this file, and the COPYING rule -- AGENTS.md "COPYING",
CLAUDE.md "Nothing is copied", and the decisions they cite, grepped by id: DEC-014, DEC-016, DEC-084, DEC-104,
DEC-105, DEC-121, DEC-131, DEC-134, DEC-201, DEC-221, DEC-265. No hypothesis was given. Nothing else was read
for direction; the tree was read as evidence. **Second reading, same day**: the coordinator's fast check
(R1 to R12 and its notes) was answered point by point; what changed is marked "second reading" where it matters.

Read by hand at the commit (accept (2)): `LICENSE`, `UCI.txt`, `books/8moves_v3.pgn`, `books/fetch_book.sh`,
`src/openings.bin` against DEC-131, the `tests/doctest` gitlink, the submodule's `LICENSE.txt` and the head of
`doctest.h`, the three files under `tests/third_party/nlohmann/`, the three perft files and the eight position
files with their `README.md` under `tests/assets/`, the CCRL extracts and every file that quotes them as rows,
`.vscode/`, the moltke template in AGENTS.md and `.cursor/rules/moltke.mdc`, the comment study's vendor-guidance
note and `adocs/comment_study.md`, and the 2026-09-10 adversarial audit's Part A.

Outside pages, all read 2026-12-06 with plain URLs and nothing identifying this project in any request. Every
download sits in its own directory under the worktree's `.tuning/s385/` (gitignored), never executed, never added:

| what | URL | what it states |
|---|---|---|
| UCI zip | https://www.shredderchess.com/download/div/uci.zip | sha256 `966de351d34302ad1c0ab7c148bd365b26c5ece7eed7a75a7ca08b5925e6343e`; member `engine-interface.txt` dated 2006-04-22 |
| UCI page | https://www.shredderchess.com/chess-features/uci-universal-chess-interface.html | "The protocol is open and can be used by everyone without license fees", "The current specification is available as a free download"; developers Rudolf Huber and Stefan Meyer-Kahlen, 2000; footer "(c) 2026 by Stefan Meyer-Kahlen"; nothing on copying the text |
| the book | https://github.com/official-stockfish/books (README, LICENSE, `8moves_v3.pgn.zip`) | zip sha256 `7e1e9dd118b4bb97d8a8b5b8a790c86e21f8509d59a27d2883767d94477be02e`; licence CC0-1.0 |
| CCRL | https://computerchess.org.uk/ccrl/ , https://computerchess.org.uk/ccrl/404/ , the 404 `rating_list_all.html` | no terms of use; "Created in 2005-2013 by CCRL team" |
| rampart | https://github.com/schnitzi/rampart: LICENSE, commit history (GitHub API), the eight JSON files at master and at `703e7dc80cf0` with that commit's tree, `README.md` and `pom.xml` (second reading) | at `703e7dc` (2024-10-23) no LICENSE in the tree and no licence in README or pom; MIT, "Copyright (c) 2025 Mark Schnitzius", from `eb9e2bcf74`, 2025-11-03 |
| nlohmann | https://github.com/nlohmann/json at tag v3.11.3 (`9cca280`) | `json.hpp` and `LICENSE.MIT` byte-identical to ours; MIT |
| doctest | https://github.com/doctest/doctest, tag v2.4.11 through the GitHub API | tag commit `ae7a135`, our gitlink; `LICENSE.txt` MIT (Viktor Kirilov), byte-identical to the submodule's |
| perft | https://www.chessprogramming.org/Perft_Results ; https://talkchess.com/viewtopic.php?p=508921 (second reading; first `p=508902`, a reply in the same thread) | the wiki is CC BY-SA 3.0; post 508921 by user `mar` ("Full name: Martin Sedlak" on the page), 2013-02-24 15:40 UTC, thread 47318, holds all 14 positions and counts; no licence stated |
| splitmix64 | https://prng.di.unimi.it/splitmix64.c | not fetched; S179's step file and the comment quote it as dedicated to the public domain |

Hosts contacted: www.shredderchess.com, computerchess.org.uk, github.com, raw.githubusercontent.com,
api.github.com, talkchess.com, www.chessprogramming.org, and a web search with generic terms. None refused.
Not read, by the excludes: any engine's source, the tutorial engine's included (DEC-104), and any code block
attributed to an engine on a wiki page.

## The table, accept (1)

`adocs/data/S385_provenance.py` reads the paths a commit tracks and writes `adocs/data/S385_provenance.tsv`; its
docstring is the specification. Columns: `id`, `kind` (file, rule or refuse), `pattern`, `files` (how many paths
the row covers at the commit), `origin` (written here, generated here by a named script or run, or a third
party), `party`, `version`, `source`, `licence` (as a file or page states it, with the date read, or "not
stated"), `admitted_by` (the decision or record), `pin`, `finding`, `note`. Rows are tried in order and the
first match covers a path. At `7f54092`: 1936 paths, 126 rows -- 110 single-file rows (every third-party file,
every subject accept (2) names and every file a finding is about as a whole -- its origin, its terms or its
quotations), 15 rules and 1 refusing row. Files a finding names for lines or constants inside them, or as evidence,
stay under a rule: F5's inherited lines in the `src/` files without a row of their own (R061, whose finding column
is F5); F10's `tests/test_search.cpp` (R064) and `tools/probe_cost.cpp` (R065); F12's `tests/debug_perft_app.cpp`
(R064); F18's `src/evaluation.hpp`, which holds the phase total and the second copy of the weights (R061); F6's
evidence `adocs/audit/2026-08-14_test_review.md` (R070); and F3's prose documents, `decisions.md`, `plan.md` and
`specs.md` (R066) among them, unrowed by choice. That is acceptable for this table and no more: a rule says where a
file sits and who admits that place, the finding names the file and holds the question, and a row per file would
repeat the finding. It is not a guard: an edit to those files passes, and F5's, F10's, F12's and F18's questions
are carried by the findings and their steps, not by the table. R064, R065, R066 and R070 name no finding.
`--list` prints every path with its row. Ids are stable: the first reading's 78 rows keep R001 to R078, the
second reading's 48 are R079 to R126 wherever the matching order puts them.

It refuses, exit 1 with nothing written, on a path no row covers, a path a refusing row matches first
(`tests/third_party/**`, R126: a vendored file needs a row of its own), a row that covers nothing, or a pinned row
whose bytes moved (`sha256:` of a blob, `gitlink:` of a submodule commit). **Pins**: every third-party file and
every accept (2) subject is pinned, except five rows naming a party in a file this project edits in the ordinary
way, where a pin would refuse every edit -- R038 `AGENTS.md`, R056 `src/openings.cpp`, R058 `src/bitboard.cpp`, R120
`adocs/testing_strategy.md`, R121 the 2026-09-10 audit (its Status lines move by rule); R057 `src/bb_tables.hpp`,
F16's file, is unpinned for the same reason; each note says so. A planted edit to one of them passes by design, and
so does any file a rule covers: a rule reads where a file is, not what it says (the review's `src/vendored.h` with a
GPL SPDX header passes `src/**`).

Seen on planted trees, non-bare clones under `.tuning/s385/`, each a commit off `7f54092` (outputs in the
hand-back's checks file):

| plant | what it does | exit |
|---|---|---|
| `b68cb1b` | adds `planted/untraced.bin` and `adocs/data/S999_planted.txt` (no step S999), deletes `UCI.txt`, appends a line to `LICENSE` | 1: two uncovered, R002 empty, R001's pin moved |
| `884e6bc` | appends a line to `tests/third_party/nlohmann/THIRD_PARTY.md` (pinned since the second reading) | 1: R008's pin moved |
| `12daf7a` | adds `tests/third_party/other/lib.hpp` | 1: refused by R126 |
| `5c39b40` | appends a line to `AGENTS.md` and to `src/openings.cpp` (unpinned by design) | 0, by design |

and at the commit, `python3 -I -B adocs/data/S385_provenance.py --commit 7f54092`: "every path covered, every row
covering, every pin holding", exit 0, the committed TSV byte for byte; exit 0 too on `7f54092` with this step's
diff committed in scratch.

**Accept (6) needs a reading, not only an exit code.** A file added under a rule, or a change to an unpinned
file, passes. So the re-run at S392's commit is
`python3 -I -B adocs/data/S385_provenance.py --commit <release> --since 7f54092`, which lists every path added,
changed or deleted since this reading with the row covering it and whether that row is pinned; each line is read
against its row before (6) is stamped. A deleted path prints without the row it had, because the release commit
has none for it; its reader looks the path up in the table at the base commit (the committed
`adocs/data/S385_provenance.tsv`, or `--list` at `7f54092`). Deleting the only file of a file row is refused
anyway, as an empty row.

**One deviation from the accept's letter**: the paths are `git ls-tree -r --full-tree` of the commit, not
`git ls-files`. The fast check showed `git ls-files` from a fresh index of `7f54092` equals it (1936 paths); ls-tree
reads the commit itself, so an index or another checkout cannot change the answer.

## Findings

Severity: high, a third party's text in the tree whose terms say nothing about copying it and that no decision
admits; medium, third-party content or an open provenance question at release scale; low, a missing notice,
record or index line, or a false sentence. None is a copy of another engine's code or table shown by this
reading; two are open provenance questions in `src/` that this reading may not settle (F16, F18).

**F1 (high). `UCI.txt` is Shredder's protocol text, and its terms are not stated.** The tracked file equals
`engine-interface.txt` in `uci.zip` with CR removed and the last empty line dropped. The file names no author and
no terms; the source page grants use of the protocol and a free download, and says nothing about copying the
text. No decision admits it; added `9cd4074` 2025-03-16 on the mailbox branch. Question Q1. Shows it:
`curl -sL https://www.shredderchess.com/download/div/uci.zip -o uci.zip; unzip -p uci.zip engine-interface.txt | tr -d '\r' | diff - UCI.txt`
(one hunk, the trailing empty line).

**F2 (medium). The CC0 book's games are all tagged as Stockfish's.** The licence has been checked before: S146
read the LICENSE text and the GitHub licence API (2026-09-03), S219's survey verified it at its URL
(2026-09-11), and the 2026-09-10 audit found the book "reproducible end to end, from a CC0 source to the shipped
bytes"; this reading's digests agree. What no record states is the content: all 34700 games carry White
"Stockfish", Black "Stockfish", Result 1/2-1/2, dated 2013.11.02 to 2013.11.04. DEC-131 says "the SAN is read by
the engine's own `algebraic_to_move` and keyed by its own `get_key`, so no other engine's code, table or output is
in the path" -- a sentence about the build path, which holds; the input's tags are the open part.
`src/openings.bin` (built by `tools/make_book`, rebuilt by S175) is linked into the binary and weights its moves
by the count of those games. Whether the lines are an engine's output the tags alone do not settle. `OwnBook`
defaults false. Question Q2. Shows it:
`grep -c '^\[White "Stockfish"\]' books/8moves_v3.pgn; grep -c '^\[Black "Stockfish"\]' books/8moves_v3.pgn; grep -c '^\[Event ' books/8moves_v3.pgn`
(34700 each).

**F3 (medium). The CCRL list is quoted as data in 49 tracked files, and CCRL states no terms.** By row patterns
(rating with interval in tabs, `list NNNN`, `anchored on ... (CCRL ...)`) and by reading, each file now has its
own row: the three windows of 433, 466 and 447 rows (R025 to R027); eight reports and anchor files (R028 to
R035); 18 anchor tables, preflights and reports of S087, S152, S240, S267 and S375 (R079 to R096); 16 readings,
probes and one script carrying anchors' list ratings (R097 to R112); S217's gap study (R113); the 2026-09-04
literature check (R114); and the step files of S152 and S375, which hold tables of anchor rows (R124, R125).
Single figures quoted in prose are not rowed, in at least 29 documents. The prose pattern below gives 51 files at
`7f54092`: 19 have an F3 row and 32 do not. Of the 32, 29 quote list figures in prose:
`adocs/data/2026-09-27_article_finetuning_comparison.md`, `adocs/data/2026-09-27_nnue_training_preparation.md`,
`adocs/data/S099_sprt.sh`, `adocs/data/README.md` (for example "Stash v21.0 (CCRL `Stash 21.0`, 2713)"), and 25
documents outside `adocs/data/`, `decisions.md`, `plan.md` and `specs.md` among them. The other three quote
nothing: a synthetic fixture in `adocs/data/S152_probe.py`, a mean of list ratings in
`adocs/data/S267_gauntlet_reading.py`, a file listing in `adocs/data/comment_study/files.tsv`. The pattern cannot
see a figure more than 80 characters from the word "CCRL" or on another line than it, a rating outside 2300 to
3499, or the list named without the word, so 29 is a floor. Question Q3. Shows it: rows,
`git grep -l -P '\t(2[3-9]|3[0-4])\d\d\t\+\d+\t[−-]\d+\t|\blist\s+(2[3-9]|3[0-4])\d\d\b|\(CCRL [^)]*\)' 7f54092 -- adocs`;
prose, `git grep -l -P '(?i)ccrl.{0,80}\b(2[3-9]|3[0-4])\d\d\b|\b(2[3-9]|3[0-4])\d\d\b.{0,80}ccrl' 7f54092`;
and the two CCRL pages above, which carry no licence or terms text.

**F4 (medium). The rampart fixtures were copied while upstream stated no licence, and the tree carries no
notice.** The eight files under `tests/assets/test_jsons/` were first committed in `8ba815f`, 2025-03-05, and are
byte-identical to upstream `703e7dc` (2024-10-23), the last upstream commit before that date. That commit's
tree has no LICENSE and its `README.md` and `pom.xml` state none. Upstream stated MIT from `eb9e2bcf74`,
2025-11-03. The tree carries one credit line in `tests/assets/test_jsons/README.md` and not the notice MIT
requires. Question Q6. Shows it: the eight `cmp`s against `703e7dc`'s raw files, its tree from the GitHub API,
and `git log --follow --diff-filter=A -- tests/assets/test_jsons/castling.json`.

**F5 (medium). 3833 lines of `src/` were last written on the `bitboard` branch; the 2026-09-10 audit compared
the core that holds most of them, and for about 1140 its text records no comparison.** Of 22904 `src/` lines
(`src/openings.bin` aside, its own row), plain `git blame` puts 18795 on `achesso`, 3833 (16.7 %) on `bitboard`
and 276 before it: `bitboard.cpp` 1475, `chesso.cpp` 918, `openings.cpp` 484, `data_structures.hpp` 233,
`search.cpp` 168, `utils.cpp` 157, `bb_tables.hpp` 137, `bitboard.hpp` 93, `log.hpp` 53, `transposition_table.cpp`
35, `utils.hpp` 24, `evaluation.cpp` 18, `openings.hpp` 16, `transposition_table.hpp` 13, four more. 3833 is a
floor: with `-w -M -C` it is 3948 `bitboard` and 509 earlier, 4457 inherited lines. Blame shows the branch of a
line's last touch, not who wrote it or what structure survived on lines touched since. `tests/` holds 489
`bitboard` and 765 earlier lines (assets, `third_party` and doctest aside); `tools/` none. No line blames to
master's `1c4fba3` ("Using the BBC piece positoin values") or `a809f0f` ("Using the CMK board values").

A line last written on `bitboard` has not changed since `ca3602e` (2026-08-02), so all 3833 were in the tree the
2026-09-10 audit read. Its F01 found three tables copied from the tutorial engine, which it states is GPL-3.0
"confirmed from the GitHub API, `license.spdx_id`"; its F02 found five mask builders transliterated; S211 closed
both. Its "What Part A checked and found CLEAN" (`adocs/audit/2026-09-10_adversarial.md`) says: "**Search,
evaluation, UCI, the legal generator, `see_ge`, `attackers_to`**: 0.00 % 12-token shingle overlap with `bbc.c`.
The rewrite above the table layer is real and thorough", and measured the inheritance then at "4415 of 11587
lines". Of the other files, file by file, with their lines among the 3833:

| file | lines | what the audit's text says of it |
|---|---|---|
| `openings.cpp` | 484 | named in "Measured scale" (68 %) and once for a code shape in another finding; not compared |
| `openings.hpp` | 16 | not named |
| `utils.cpp` | 157 | named in "Measured scale" (100 %) and in F33 for undefined behaviour; not compared |
| `utils.hpp` | 24 | not named |
| `log.hpp` | 53 | named in "Measured scale" (100 %) only |
| `data_structures.hpp` | 233 | compared in part: F02 compares its lines 14 to 18, the five debug positions, with the tutorial's; S211 rewrote those lines (`bbd387e`), so none of the 233 is among them. Named in "Measured scale" (58 %) and for three bugs; the rest not compared |
| `transposition_table.cpp`, `.hpp` | 35, 13 | named for a race (F11), its semantics checked as correct; not compared |
| `bb_tables.hpp`, the five literal tables (F16) | 125 | the file named in F01 and "Measured scale" (73 %), its magics reproduced; of the five, `file_masks` named in F02 as a use; none compared |

Those come to 1140 lines (484 + 16 + 157 + 24 + 53 + 233 + 35 + 13 + 125). The clean sentence covers "the rewrite
above the table layer"; `bitboard.hpp`'s 93 `bitboard` lines hold the magic lookups, `count_bits` and
`get_lsb_index`, table-layer code that the audit names only for dead code (F33), so with them the uncompared set is
about 1233 lines. Whether the audit compared any of these without saying so is not recorded. This reading may not
open the tutorial's source (DEC-104, the excludes), so they stay uncompared. Question Q4. Shows it:
`git rev-list ca3602e..7f54092` (achesso), `git rev-list 56d198d` (before bitboard), and per file of
`git ls-tree -r --name-only 7f54092 -- src` except `src/openings.bin`, `git blame --porcelain 7f54092` (and again
with `-w -M -C`), each line's commit classed by the two lists.

**F6 (low). The perft fixtures do not name their sources.** `perft.json` and `debug_perft.json` carry the Chess
Programming Wiki's Perft Results positions (the site CC BY-SA 3.0; Kiwipete credited there to Peter McKenzie);
`talkchess_perft.json` is post 508921 of TalkChess thread 47318, by user `mar`, whom the page names Martin Sedlak,
2013-02-24, all 14 positions and counts, no licence stated. Positions and node counts are facts (S211's excludes),
and Stockfish re-derived the 56 node counts of `perft.json` and `talkchess_perft.json`
(`adocs/audit/2026-08-14_test_review.md`), but the tree states neither origin. Shows it: `ls tests/assets/perft_json/`
(no README) and the two pages.

**F7 (low). `tests/doctest` is admitted by no decision, and its URL is SSH.** The gitlink `ae7a135` is tag
v2.4.11; MIT (Viktor Kirilov), `LICENSE.txt` byte-identical to upstream. `doctest.h` says the library "is
heavily influenced by Catch" (BSL-1.0) and "The expression decomposing templates are taken from lest" (BSL-1.0);
its CMake scripts are BSD-3-Clause and its logo CC BY 4.0. `.gitmodules` reads
`git@github.com:doctest/doctest.git`, which a reader without a GitHub key cannot fetch. Shows it:
`git ls-tree 7f54092 tests/doctest; cat .gitmodules; sed -n 20,36p tests/doctest/doctest/doctest.h`.

**F8 (low). `tests/third_party/nlohmann` is admitted by S229 and its own `THIRD_PARTY.md`, not by a decision.**
`json.hpp` (`9bea4c80...`) and `LICENSE.MIT` (`86b998c7...`) are byte-identical to v3.11.3, as `THIRD_PARTY.md`
states; 45 SPDX tags, all MIT; `json.hpp` names four more holders under them (Hoehrmann, Loitsch, Nemerson for
Hedley, the Abseil Authors). Shows it: `sha256sum tests/third_party/nlohmann/*` against that file.

**F9 (low). The moltke template states no author or licence in the tree.** AGENTS.md above "Project rules" is
the moltke v1 base (DEC-109) and `.cursor/rules/moltke.mdc` its pointer. The plugin manifest on this machine,
which is not tracked, names the repository owner as author and MIT; the tree says neither. Shows it:
`git grep -n -i moltke 7f54092 -- AGENTS.md .cursor | grep -i -E 'licen|author|copyright'` (nothing).

**F10 (low). splitmix64 is transcribed three times, and no decision names the exception.** `src/bitboard.cpp`
`project_random_next` writes out the generator with the three constants of Vigna's public-domain reference
(S179); `tests/test_search.cpp` writes the same generator out twice more, inline, in a transposition-table
test (from the comment "A fixed splitmix64 stream"). Its increment alone, the 64-bit golden-ratio constant, also
serves as an arbitrary key in a `tests/test_search.cpp` correction-history case and as a multiplier in
`tools/probe_cost.cpp`. DEC-104 says nothing is copy-pasted; DEC-121's exception covers an interchange format's
constants only. A decision, proposed, covering `src/` and `tests/`. Shows it:
`git grep -n -i -E 'splitmix|bf58476d1ce4e5b9|94d049bb133111eb|9e3779b97f4a7c15' 7f54092 -- src tools tests`.

**F11 (low). Two comment-study documents quote leaked or extracted agent prompts.**
`adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md` holds 50 double-quoted strings
of 120 characters or more; among its sources are agent system prompts it labels [P2], "prompt from a third-party
extraction or leak, provenance unverified": Claude Code's, "extracted from the npm bundle", and Cursor's, Amp's,
Devin's and Kiro's from a third-party collection. `adocs/comment_study.md` quotes [P2] text too (lines 76, 108,
110 and 126, two of them Claude Code's comment rules). Quoted a sentence or two each; removed at S428 (DEC-411 (5)).
Question Q5. Shows it: `git grep -n '\[P2\]' 7f54092 --` on both files.

**F12 (low). `LICENSE` says "Copyright (c) 2021 Maksym Bodnar"; the first commit is 2025-02-26.** No other
tracked file names a copyright holder; `tests/debug_perft_app.cpp` carries a bare `@copyright Copyright (c) 2025`
with none. The owner's call at the cut. Shows it: `head -3 LICENSE; git log --reverse --format=%ad --date=short | head -1`.

**F13 (low). 107 of the 1279 files under `adocs/data/` have no row in its README.** 106 are named for a step that
exists, which is what R078's condition checks; the 107th is `README.md` itself. Shows it: the README's first
cells against `git ls-tree -r --name-only 7f54092 -- adocs/data`.

**F14 (low). `books/fetch_book.sh` says the repository "bundles nothing whose licence is unstated".** False given
F1, F3, F4 and F6. A false statement for S386's clean-up. Shows it: `grep -n 'unstated' books/fetch_book.sh`.

**F15 (low). Eight documents quote or record reading other engines' source.** Found by two sweeps over every
tracked document: links into a code host's source files, and source-file names in documents that no file in
this tree has (`bbc.c`, `search.c`, `evaluate.c`, `uci.c`, `timeman.cpp` and the like), each hit read:

| document | what it does with another engine's source |
|---|---|
| `adocs/audit/2026-09-10_adversarial.md` (R121) | quotes four lines of the tutorial engine's `bbc.c`, GPL-3.0 by its own F01, as evidence, and records a shingle comparison against it |
| `adocs/testing_strategy.md` (R120) | quotes two items of Stockfish source (`engine.cpp`'s `nodestime` option line, a `timeman.cpp` comment) and links Stockfish's `search.cpp` and Arasan's `unit.cpp` |
| `adocs/data/2026-09-04_plan_review_literature_check.md` (R114) | confirms claims by reading Leorik's `Evaluation.cs` and `Features.cs` (A2), Ethereal's `search.c` (A6), Weiss v1.2's `evaluate.c`, `search.c`, `movepicker.c` (A9 to A11), Stash's `evaluate.c` (A15); quotes Stockfish PR #2401's diff comments (A17); its inventory line lists source files of Stockfish, Ethereal, Berserk, Weiss, Stash and Leorik as fetched |
| `adocs/data/S264_anchors.md` (R034) | names lines of Weiss's and Stash's source (`uci.h`, `uci.c`, `search.c`, `threads.c`) read to configure their binaries as anchors |
| `adocs/plan_done/S186_block_three_enrichment.md` (R122) | records that S121's mobility-area term "is Stash's, from its `evaluate.c` and changelog"; S121's own record cites the changelog |
| `adocs/plan_done/S188_check_extension_in_loop.md` (R123) | records that Ethereal's master `search.c` still carries a check extension |
| `adocs/plan_done/S375_anchors_past_the_nine_for_the_interval.md` (R124), `adocs/plan_done/S152_rating_checkpoint_after_search_block.md` (R125) | build anchors from their source and name files in build errors |

Nothing of it reached code that this reading found. DEC-104 allows adaptation where a licence consents and says
nothing of reading for facts or of quoting a line as evidence. A decision, proposed. Shows it:
`git grep -n -I -o -P '(raw\.githubusercontent\.com|github\.com|gitlab\.com)/[^ )\]>"]*\.(c|cc|cpp|h|hpp|rs|cs|go)\b' 7f54092 -- adocs '*.md'`
and `git grep -l -w -F <name> 7f54092 -- adocs '*.md'` for each foreign name.

**F16 (medium). Five literal tables in `src/bb_tables.hpp` were typed on `bitboard` and no record settles their
origin.** `file_masks`, `rank_masks`, `isolated_file_masks`, `passed_w_pawns_masks` and `passed_b_pawns_masks`,
320 values in 125 lines, were last written in `b5ebd83` ("Add missing evaluations", git author "Max") and
`839eae9` ("Add more to evaluation", git author Maksym Bodnar), both 2025-05-20 on the `bitboard` branch. Their
values are fixed by the board's geometry whatever their origin, as F01 said of the relevant-bit counts ("The
values are geometric facts and prove nothing on their own"). S211's accepts name only the three tables F01
found. The five are named as uses -- the 2026-09-10 audit's F02 reads `~file_masks[7]` in a builder, S022 and S134
use `rank_masks`, S027 notes that three of them "exist in `bb_tables.hpp`" -- but no audit and no step examines
where they came from. Whether they were copied needs the comparison this reading may not make. Deriving them does
not, and leaves no text of unsettled origin behind: a step is proposed, landing behind S126, that derives all five
at compile time from the geometry as S211 did for the others; proves neutrality the project's way, by INV-6
(`tools/search_bench.py`, identical node counts and best moves), perft over all its columns as S211 ran it, and an
unchanged `Bench:`; compares the derived tables once against today's 320 literals with a throwaway program, its
output recorded under `adocs/data/`, the literals then gone from the tree; and tests the derived tables as
predicates over the geometry, as S211's are, not as a golden copy of the literals. Shows it:
`git blame -s 7f54092 -- src/bb_tables.hpp | grep -E '^(b5ebd83|839eae9)'`;
`git grep -n -E 'file_masks|rank_masks|isolated_file_masks|passed_[wb]_pawns_masks' 7f54092 -- adocs`.

**F17 (low). `src/bb_tables.hpp`'s S211 header is false.** It says "Every table further down that is not a magic
is derived here rather than typed"; the five tables of F16 are typed. A false statement for S386's clean-up, or
for F16's step if that lands first. Shows it: `sed -n 7,10p src/bb_tables.hpp` beside F16's command.

**F18 (medium). `phase_value {0, 1, 1, 2, 4, 0}` is unfitted and no origin is stated for it.** The game-phase
weights in `src/eval_tables.hpp` (pawn 0, knight 1, bishop 1, rook 2, queen 4, king 0, summing to
`GAME_PHASE_MAX` 24 in `src/evaluation.hpp`) were written as `phase_values` by `97e1273` (2026-08-08, S009) and
moved to `phase_value` by `2fcb15b` (2026-08-09); no comment, step or decision states where the numbers come
from, and no fit has touched them. DEC-084 as amended by DEC-105 says "**no constant ships unfitted**: a seed is
where our own tuner or SPSA run begins, and what ships is what our fit returned on our own self-play data", and
"A number may seed a fit or an SPSA run only if it originates in a publication about the technique -- a paper, an
article, the wiki's own derivations and example formulas. A number that originates as another engine's tuned
output is never a seed, wherever it is republished". The fast check reports that the wiki's Tapered Eval page
presents a phase computation "as follows in Fruit", with its values in a code block nobody here has read. So
whether this weighting is a publication's, an engine's or a convention is unsettled, and this reading may not
read that code block to settle it. Question Q7. Shows it:
`git log --format='%h %ad %s' --date=short -S'phase_value[6] = {0, 1, 1, 2, 4, 0}' 7f54092 -- src` and
`git show 97e1273 -- src/evaluation.cpp`.

## Accept (3): the outside-source comments

The first reading's pattern, as run:

```
git grep -n -i -I -P 'https?://|www\.|adapted from|taken from|copied from|ported from|borrowed|inspired by|written out from|reference implementation|verbatim|public domain|\b(stockfish|ethereal|weiss|lynx|berserk|stormphrax|leorik|blunder [0-9]|rustic|stash v|koivisto|komodo|rybka|fruit|crafty|igel|caissa|obsidian|viridithas|seer|halogen|minic|altair|pesto|rofchade|texel|arasan|laser|rodent|vice|sgambetto|nawito|puffin|fabchess|inanis|drofa|marvin|topple|bread engine|shredder|polyglot|fathom|sunfish|lc0|leela|cpw|chessprogramming|talkchess|wikipedia|wiki|tutorial)\b' 7f54092 -- src tools tests ':!tests/third_party' ':!tests/doctest'
```

321 hits at `7f54092`, every one read. Classed by a scratch script, then by reading:

| class | hits | reading |
|---|---|---|
| Stockfish, python-chess, fastchess, cutechess as tools and oracles | 82 | allowed: a binary is a tool (DEC-016), the oracle rule (DEC-023) |
| other engines named as match anchors or test fixtures' names | 51 | allowed: binaries played, their names data |
| published descriptions: CPW pages, papers (Buro's ProbCut, Figure 2), other engines' measured figures, PRs and published bugs (Lynx, Weiss, Stormphrax), the wiki's forms | 88 | allowed: ideas and descriptions (DEC-014, DEC-221). Seeds from the wiki (delta, razor, futility margins) are DEC-134 form (a), read in chesso's own scale and fitted since; Lynx and Weiss figures are cited as evidence, never as seeds (DEC-105) |
| formats and standards: Polyglot (DEC-121), FIPS 180-4, the perftree interface | 33 | allowed |
| ordinary English: "taken from" and "verbatim" about this project's own code | 56 | no outside source |
| splitmix64 | 2 | F10 |
| rampart's own data inside its files (YouTube references in `castling.json`, the README credit) | 5 | F4 |
| the tutorial: the 2023 magics and a constant's old name, both history of what S179 and S211 replaced | 4 | closed by S179, S211 |

**Second reading: the sources those 321 miss.** The pattern above, extended with
`|reproduced from|\b(splitmix\w*|vigna|rampart|perftree|buro|heinz|spall|openbench|fishtest|lague|youtube|syzygy)\b`,
gives 361 hits, 40 new: splitmix64 in `src/` and `tests/` (F10); "reproduced from the format description" in
`src/openings.cpp` (DEC-121); Buro's ProbCut and Heinz's futility margins in `src/search.cpp`,
`src/search_params.hpp` and `tools/spsa_s261.json` (publications, DEC-134 form (a)); Spall 1992 and 1998 and
fishtest's and OpenBench's SPSA conventions in `tools/spsa_driver.py` and `tests/test_spsa_driver.py`, among them
`R_END` 0.002, the driver's default, described in the test as "the seed value from OpenBench and the fishtest
era" (the test's convergence run uses 0.008, S261's config 0.004), and `ALPHA` 0.602 and `GAMMA` 0.101 from
"Spall 1998 section 2, and OpenBench's defaults, which are the same figures"; the Syzygy tables as an oracle; the perftree tool; rampart named in `tests/test_chesso.cpp` and
`tests/test_movegen.cpp` (F4). A wider pattern for citations, `(?i)based on|derived from|\bcredit|\bpapers?\b|according to|\bet al\b|as (described|given|published|stated) (in|by)|\b(19[5-9]\d|20[0-2]\d)\)`,
gives 107 hits, 105 beyond the 361, read: the publications among them are Buro's paper again, Kingma and Ba
(2014) and Duchi, Hazan and Singer (2011) with Adam's published defaults in `tools/tuner_optimiser.hpp`, Grant
(2020) in `tools/tuner_trace.hpp` and `src/eval_trace.hpp`, the thread on Grant's paper in
`tests/test_tuner_gradient.cpp`, and the ProbCut origin paper in a `tests/test_search.cpp` comment; the rest is
ordinary English ("derived from the margin", "credited"). `R_END` is a tuning tool's default taken from test
frameworks, not an engine's constant, and never ships in the engine, so DEC-084's text does not reach it; no
record says so.

No text, code or table from another engine was found in a comment or beside one.

## Accept (4): the evaluation constants

`src/eval_tables.hpp`'s piece values and piece-square tables are S083's fit; its header names
`.tuning/s083/curve/s0/fit_6226944_s1.hpp`, read on this machine (gitignored), sha256 `f7ccdb7f...` as the header
states, stamped engine `8555e6d-dirty`, corpus sha256 `2e0e3de9...`, K 0.7237, validation loss 0.071838, on
S082's pool of chesso self-play. The weights of `src/evaluation.cpp`, by family, as the code and its comments
stand at `7f54092` (second reading: the first said every family was fitted, which is false for the zeros):

| family | state at `7f54092` | since | by |
|---|---|---|---|
| passed pawns and candidates | fitted | S034, S100, S123, S134, S135 | `tools/tuner`, from zero |
| pawn structure: flat terms, isolated by file, phalanx, supported, weak unopposed, isolated-backward | fitted (isolated-backward's eg 0, dropped by the screen) | S027 to S125 | `tools/tuner` |
| doubled by file, backward by rank | zero, in no expression, dropped by S125's screen | `b5f133c`, 2026-10-30 | -- |
| piece placement | fitted | S027, S037, S065, S083, S135 | `tools/tuner` |
| outposts and space | zero, in no expression until a fit | `c41996f`, 2026-12-01 (S102) | -- |
| tempo | zero: S027's fit (mg 10) read no SPRT verdict and was reverted | `807091f`, 2026-08-13 | -- |
| endgame scale, 13 cells | the identity F = 128 (DEC-134 form (b)) | `96b70fc`, 2026-11-06 (S124) | -- |
| mop-up | fitted by SPSA on conversion (S124 P1), shipped by S369 | `b5948dd`, 2026-12-02 | SPSA |
| mobility | fitted | S083, S121 | `tools/tuner` |
| threats and hanging pieces | fitted | S101, S123, S125 | `tools/tuner`, from zero |
| king safety: cells, checks, weak squares, storm, curve | fitted | S122 | `tools/tuner`, from zero |
| king-safety defenders | zero, dropped by S122's screen | `b62becb`, 2026-11-02 | -- |
| game phase, `phase_value` in `src/eval_tables.hpp` | unfitted, origin not stated | `97e1273`, 2026-08-08 (S009) | F18 |

The fixed derivations stated in the code are the project's own (45 = floor(sqrt(2048)), F = 128). Every
`adocs/data/` record those comments cite exists. `tools/datagen` plays from eight uniformly random plies filtered
by chesso's own score; no external engine or book is in the corpus path. A zero seeds nothing. **No published
table seeded a fitted family; `phase_value` is the one constant whose origin is open (F18).**

## What could not be established

- Whether the inherited lines (F5) and the five tables (F16) hold text from the tutorial engine beyond what S211
  removed: reading that source is excluded here.
- Whether `phase_value` is a publication's, an engine's or a convention (F18): the one page pointed to puts its
  values in a code block attributed to an engine, which this reading may not read.
- Whether any third party's terms are adequate for an MIT tree, rampart's later grant over its earlier copy
  included: the owner's (excludes).
- Whether the 8moves_v3 lines are an engine's output: the tags say Stockfish and nothing more (F2).
- `tools/verify_fit.py` was not run; no family was traced to its fit record one by one beyond the comments' cited
  records existing; S126's refit is pending its SPRT and is accept (6)'s if it lands.
- The talkchess forum's own terms were not read; moltke's licence is known only from an untracked manifest; the
  50 long quotations in the vendor note were not classified one by one.

**`touches:` is left as written**: it still names the `plan_todo/` path and not `adocs/data/README.md`, which
this step edits by the brief.

## Questions for the owner (DEC-265)

**Q1. Does `UCI.txt` stay in the tree?**
*Why it is needed.* `UCI.txt` is the 2006 UCI protocol text, copied from Shredder's `uci.zip` (line endings
aside). The file names no author and no terms. Its source page says the protocol "is open and can be used by
everyone without license fees" and the specification "is available as a free download"; it says nothing about
copying the text. No decision admits it, and the version ships the tree under MIT. Whether those words let the
text sit in the tree is a legal reading, and S385's excludes make it the owner's.
*Options.*
(a) Keep it, admitted by a decision that quotes the page. Changes: one decision and a third-party note. Costs:
minutes. Risks: the agent reads the page's two sentences as granting use of the protocol and a download, not
copies of the document; if that reading is right, the tree redistributes the text without a grant, and DEC-201
deleted files whose rights could not be stated. Leaves unmeasured: the author's view.
(b) Remove it and cite the URL with the zip's sha256, the way DEC-201 removed files whose rights could not be
stated. Changes: the file goes, and the comments, tests and documents that cite it by line are reworded to cite
the published file (comments only, bench unchanged). Costs: about an hour, inside S386's clean-up. Risks: the
page may move; the digest still identifies the text. Leaves unmeasured: whether every citation by line still
lands where it meant to once it points outside the tree.
(c) Ask the author for permission. Changes: depends on the answer. Costs: an open wait before the cut, and the
request names the project, so only the owner can send it. Risks: delays the version. Leaves unmeasured: until
an answer comes, everything (a) leaves unmeasured.
*Recommendation:* (b). Weakest point: the tree loses its offline copy of the text its comments cite, and a
citation into an outside file is harder to check than one into the tree.

**Q2. Does the built-in book stay, given that every one of its source games is tagged as Stockfish's?**
*Why it is needed.* `books/8moves_v3.pgn` is CC0-1.0, checked by S146, S219's survey and the 2026-09-10 audit,
and matches its pinned digests. All 34700 games carry White "Stockfish", Black "Stockfish", Result 1/2-1/2, dated
November 2013. DEC-131 built `src/openings.bin` from it, which is linked into the engine binary; its sentence "the
SAN is read by the engine's own `algebraic_to_move` and keyed by its own `get_key`, so no other engine's code,
table or output is in the path" speaks of the build path, not of where the PGN's lines came from. The tags do
not settle whether the lines are an engine's output, and the agent may not judge the moves. The book is not
training data, `OwnBook` defaults false, and no recorded measurement has played a book move (DEC-131).
*Options.*
(a) Keep it, and record by decision what the tags say and that the book is CC0 play-time data, neither a table nor
a training input. Changes: one decision beside DEC-131, which is not edited. Costs: minutes. Risks: the release
binary carries a book whose source names another engine 69400 times. Leaves unmeasured: how the lines were made.
(b) Replace it with lines made here, for example `datagen`'s random plies filtered by chesso's own score, and
rebuild with `tools/make_book`. Changes: a step; a new PGN, a new `src/openings.bin`, other openings with `OwnBook`
on. Costs: a step and a short `datagen` run. Risks: a narrower or odder book. Leaves unmeasured: book quality,
which no measurement here plays.
(c) Drop the built-in book. Changes: the UCI surface (`specs.md`, `MANUAL.md`, `test_uci_surface`). Costs: a step.
Risks: a GUI expects `OwnBook` to do something (DEC-131's reason for keeping it). Leaves unmeasured: what users
of `OwnBook` lose, which nothing here records.
*Recommendation:* (a): the CC0 grant is explicit, the book is off by default and nothing measured uses it.
Weakest point: if the owner reads DEC-016's "another engine's output" broadly, (a) keeps exactly that in the
shipped binary.

**Q3. Do the CCRL list quotations stay as they are?**
*Why it is needed.* 49 tracked files hold rows of the CCRL Blitz list (engine, rating, interval, games): the three
windows of 433, 466 and 447 rows that S152, S264 and S375 chose anchors from, and 46 smaller files -- anchor tables,
preflights, reports, readings, probes, two step files -- that quote their anchors' ratings; at least 29 more quote
single figures in prose. They are the evidence the rating verdicts name. The CCRL pages state no terms of use, only
"Created in 2005-2013 by CCRL team". Whether a compiled list carries rights is a legal reading, and the owner's.
*Options.*
(a) Keep them, with a decision that names the source, the dates read and that no terms are stated. Changes: one
decision. Costs: minutes. Risks: the tree republishes a third party's compiled list without stated terms.
Leaves unmeasured: CCRL's view.
(b) Trim each of the three windows to the rows its step used, keep URL, date and the saved page's sha256, move the
full pages to the owner's archive (DEC-235), and leave the 46 small files, which quote only the anchors. Changes:
three evidence files shrink. Costs: a step, and a check that no script or test re-derives from the full windows.
Risks: a re-derivation that needed the full window can no longer be run from the tree. Leaves unmeasured: the
dropped rows, and CCRL's view of the small files.
(c) Replace the three windows with URL, date and digest only. Changes: the evidence leaves the tree. Costs: a step.
Risks: the verdicts that name them are no longer checkable from the repository. Leaves unmeasured: CCRL's view of
the 46 small files, which stay.
*Recommendation:* (a): in the agent's reading ratings are facts; the files are small beside the list and they are
evidence a verdict names. Weakest point: the agent reads "no terms stated" as "none granted"; if a list is
protected where the owner publishes,
(a) is the exposure.

**Q4. Is the tutorial comparison extended to the inherited lines its record does not compare, before the version?**
*Why it is needed.* 3833 of 22904 lines in `src/` (16.7 %; 4457 counting moved and copied lines) were last
written on the `bitboard` branch, which followed a tutorial engine the 2026-09-10 audit states is GPL-3.0 (its F01,
from the GitHub API). All of them were in the tree that audit read. It found three copied tables and five
transliterated builders (F01, F02), closed by S211, and recorded "0.00 % 12-token shingle overlap with `bbc.c`" for
search, evaluation, UCI, the legal generator, `see_ge` and `attackers_to`, "the rewrite above the table layer". Its
scale paragraph names `openings.cpp`, `utils.cpp`, `log.hpp`, `data_structures.hpp` and `bb_tables.hpp`, and its F02
compares five lines of `data_structures.hpp`, since rewritten. Its text records no comparison for `openings.cpp` and
`.hpp`, `utils.cpp` and `.hpp`, `log.hpp`, the rest of `data_structures.hpp`, `transposition_table`, or
`bb_tables.hpp`'s five literal tables (F16): 1140 of the 3833 lines. With `bitboard.hpp`'s 93, table-layer code that
the clean sentence does not cover and the audit names only for dead code, it is about 1233. S385 may not read that
source (DEC-104, its excludes). A re-run would add a recorded comparison for those files at the release tree. It
would not show authorship, it would not settle tables whose values the geometry fixes (F01: "geometric facts and
prove nothing on their own"), and it would add nothing to the files already recorded clean unless they changed.
*Options.*
(a) Authorise a clean auditor to compare those lines, `bitboard.hpp`'s included, against the tutorial's source at
the release candidate, as the 2026-09-10 audit did, writing nothing into `src/`. Changes: one audit report; any finding
becomes a step before the cut. Costs: one agent session of an hour or two, no machine. Risks: it may find more to
rewrite and delay the version. Leaves unmeasured: authorship, and structure the shingle method does not see.
(b) Accept the 2026-09-10 record and S211's close, recorded by decision, and let F16's derivation step settle the
five tables without any reading. Changes: one decision. Costs: minutes. Risks: whatever sits in those lines
ships unexamined. Leaves unmeasured: those lines, about 1108 once F16's 125 are derived (1015 without
`bitboard.hpp`).
*Recommendation:* (a), scoped to those lines: the cost is small against the claim the release makes.
Weakest point: the audit's clean result on the core and F16's step leave mostly utility and I/O code, so the
expected yield is low and the auditor may report structural likeness the owner then has to judge case by case.

**Q5. Do the leaked-prompt quotations in the comment study stay?**
*Why it is needed.* Two documents of the comment study quote a sentence or two from agent system prompts they
label "prompt from a third-party extraction or leak, provenance unverified" ([P2]):
`adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md` (Claude Code's, extracted from an
npm bundle; Cursor's, Amp's, Devin's and Kiro's from a third-party collection) and `adocs/comment_study.md`
(lines 76, 108, 110 and 126). The quotations are short and analytical, but their source is not their owners'
publication, and both documents ship with the tree.
*Options.*
(a) Keep them, with a decision that short quotations kept as study evidence stay. Changes: one decision. Costs:
minutes. Risks: the release redistributes text its owners did not publish. Leaves unmeasured: their view.
(b) Replace the [P2] quotations with a paraphrase and the link in both documents, keeping the vendor-published
([V]) and vendor-repository ([P1]) quotations. Changes: two documents. Costs: a step of about an hour. Risks: a
reader can no longer check the exact wording from the tree. Leaves unmeasured: whether each paraphrase holds.
(c) Remove the [P2] passages. Changes: the study loses part of its evidence. Costs: minutes. Risks: the study's
conclusions that cite those passages lose their support. Leaves unmeasured: what the study would have concluded
without them.
*Recommendation:* (b). Weakest point: short analytical quotation is ordinary practice, so (b) spends fidelity on a
risk that may be small.

**Q6. Do the rampart fixtures stay, and under which terms?**
*Why it is needed.* The eight position files under `tests/assets/test_jsons/` were committed on 2025-03-05 and are
byte-identical to upstream rampart's commit `703e7dc` of 2024-10-23, the last before that date. At that commit
upstream had no LICENSE file, and its `README.md` and `pom.xml` state no licence. Upstream added an MIT licence,
"Copyright (c) 2025 Mark Schnitzius", on 2025-11-03. The tree today carries one credit line in
`tests/assets/test_jsons/README.md` and no licence text. Whether the later MIT grant covers the earlier copy is a
legal reading, and the owner's.
*Options.*
(a) Keep them, add upstream's MIT notice beside them with the commit the copy matches, and record by decision that
the project reads the 2025 grant as covering it. Changes: one note file and one decision. Costs: under an hour.
Risks: if the grant does not reach the earlier state, the notice does not cure it. Leaves unmeasured: the
author's view of the earlier copy.
(b) Replace them with upstream's current MIT-licensed files and add the notice. Changes: eight fixtures and their
note; the tests that read them run on the new content. Costs: a step, the fixtures' tests re-run in both builds.
Risks: today's files add fields and change content (`castling.json` by 295 diff lines), so cases may move.
Leaves unmeasured: whether every case the old files carried survives.
(c) Ask the author to confirm the grant covers the 2024 state. Changes: depends on the answer. Costs: an open wait;
the request names the project, so only the owner can send it. Risks: the cut waits on a reply that may not come;
silence settles nothing and puts the question on record; a refusal leaves (b) or removal as the only routes, later.
Leaves unmeasured: until an answer, what (a) leaves.
*Recommendation:* (b): it puts bytes in the tree that the grant unambiguously covers. Weakest point: it changes
test inputs before a release for a provenance reason, and a case that disappears weakens the generator tests.

**Q7. How is `phase_value` settled?**
*Why it is needed.* The game-phase weights `phase_value {0, 1, 1, 2, 4, 0}` (summing to 24) in
`src/eval_tables.hpp` have been in the engine since S009 (2026-08-08) and no fit has touched them; no comment,
step or decision states where they come from. DEC-084 as amended by DEC-105 says no constant ships unfitted, and a
number may seed only if it originates in a publication about the technique, never as an engine's tuned output. The
one page the fast check pointed to presents a phase computation "as follows in Fruit", in a code block nobody here
has read, and the agent may not read it to settle the question. So the origin is unsettled. The weights are
written out a second time as `men_in_phase_units` in `src/evaluation.cpp` (knight 1, bishop 1, rook 2, queen 4),
which keys S124's endgame cells (the material-difference column) and the mop-up gate (two units or more);
`src/evaluation.hpp` says of those cells "(phase_value), so no boundary below moves with a refit". Searched with
`git grep` over `src`, `tools` and `tests` for `phase_value`, `GAME_PHASE_MAX`, "phase units",
`men_in_phase_units` and literal weight sets (`1, 1, 2, 4`; knight 1 to queen 4 in words; `2 *` and `4 *` a count
of rooks or queens): no third site in the engine. What else follows the weights: the total `GAME_PHASE_MAX` 24;
test values computed from them (the game-phase cases in `tests/test_evaluation.cpp`); the phase every stored corpus
position carries (`tools/tuner_trace.hpp` range-checks it, and `tests/test_tuner_gradient.cpp` names "the corpus a
change to phase_value would leave behind"); and three S124 evidence scripts under `adocs/data/` that write them out
again.
*Options.*
(a) Admit them by decision as the definition of game phase (what counts toward the middlegame), not a tuned weight.
Changes: one decision. Costs: minutes. Risks: if the numbers are an engine's, DEC-105 says even a seed is barred,
and a decision would be keeping one unfitted. Leaves unmeasured: where the numbers come from.
(b) Fit them with the project's own tools behind S126 and ship what the fit returns, by SPRT, seeded in one of
DEC-134's three forms: "a value from a publication about the technique with its URL, a derivation procedure over
chesso's own data or scale that the owning step runs at its start, or the range midpoint, stated as such" -- (c)'s
derivation is the second form, the midpoint of a stated range the third. (The second reading called equal seeds
form (b); they are none of the three.) Changes: the tuner or an SPSA run gains phase weights, which enter every
tapered term multiplicatively and are not a linear cell of the present tuner; `men_in_phase_units` either follows
the fit, and S124's endgame-cell boundaries and the mop-up gate move with it, or is decoupled from `phase_value`
by decision and keeps today's units; stored corpora carry phases computed under the old weights and are
re-labelled or regenerated before the next fit. Costs: tuner work plus a run and an SPRT. Risks: a fit landing on
{1, 1, 2, 4} looks like keeping the old numbers, and DEC-105 notes a seeded-then-refit vector converges near its
seed. Leaves unmeasured: whether a phase other than material weighting would serve better.
(c) Derive them from the engine's own fitted material values (each piece's weight in proportion to its fitted
value, scaled to a whole-number total), DEC-134's second form, and SPRT the change. Changes: four constants and the
derivation in place, and the same second site as (b): `men_in_phase_units` follows, moving S124's cell boundaries
and the mop-up gate, or is decoupled by decision; the corpora's stored phases as in (b). Costs: a step and an SPRT.
Risks: a derivation chosen by the agent is still a choice, and the SPRT may read zero. Leaves unmeasured: whether
the derivation is better than a fit.
*Recommendation:* (b), seeded by (c)'s derivation: it is the route DEC-084 prescribes and it leaves no number of
unknown origin in the binary. Weakest point: the tuner does not fit multiplicative weights today, so this costs
tooling before it costs a run, inside a phase that is meant to be closing, and moving the endgame cells reopens
S124's boundaries.
