id:         S412
goal:       `tests/assets/perft_json/` states where each file's positions and counts come from, beside the files (S385's F6)
accepts:    (1) a `README.md` in the directory names, per fixture, the source S385's F6 records and what that source states of its terms, each re-read at the step with its URL and the date read: the Chess Programming Wiki's Perft Results page for `perft.json` and `debug_perft.json`, and the TalkChess post F6 names for `talkchess_perft.json`; where a source states no terms the README says that and no more; (2) it says which counts this project re-derived itself and how: the 2026-08-14 re-derivation with a Stockfish binary covered the 56 counts of `perft.json` and `talkchess_perft.json` only, so a reader knows which numbers rest on a source and which on a run made here; (3) the three fixtures are byte-identical before and after; (4) `adocs/data/S385_provenance.py` gains a row for the README and exits 0 on the step's own commit, its table re-written; (5) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked; no `src/` change
touches:    tests/assets/perft_json/README.md (new), adocs/data/S385_provenance.py, adocs/data/S385_provenance.tsv
excludes:   changing a fixture; deciding whether a source's terms are adequate, which is the owner's (S385's excludes); re-deriving `debug_perft.json`'s counts, a step of its own if it is wanted
decisions:  DEC-016, DEC-142
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator (DEC-185)
done:       2026-12-06. (1) `tests/assets/perft_json/README.md` names per fixture the page F6 records, each read today at its URL: the wiki's Perft Results page for `perft.json` and `debug_perft.json`, its footer's licence line quoted with the page's credits; TalkChess post 508921 by "mar" ("Full name: Martin Sedlak"), 2013-02-24, for `talkchess_perft.json`, which states no licence or terms, and the forum's "Terms of use" page, read as well and quoted on what users post, which says nothing about copyright in posts or about copying them. (2) It quotes the 2026-08-14 record, says which 56 of the 63 node counts at depth 1 or deeper that run covered (an inference, said so) and names the seven it did not; it also names S205's python-chess recount, its 23 layers and the columns its script compares, which F6 and this accept do not (see "Where this differs"). (3) The fixtures' sha256 before and after: `45aeeb9e...` `debug_perft.json`, `1b270d7b...` `perft.json`, `b36ac313...` `talkchess_perft.json`, as at `15a29c9`. (4) R127 added and pinned to the final README; five clauses of R009 to R011 re-worded in the first round, and `PERFT_NOTE` and R011's origin and party in the second; the script exits 0 on a scratch commit of the final tree, with `--since 15a29c9` listing exactly this step's paths, and exits 1 on two plants, the README removed (R127 covers nothing) and the README edited (R127's pin moved), all in the hand-back's checks; the `.tsv` untouched, by the amendment. (5) The TESTS gate in both builds and the format check are the coordinator's, to run on this diff: by the brief this agent compiled nothing and ran no suite. No `src/` change. `DEV_MANUAL.md` and `MANUAL.md` checked: neither states the fixtures' sources or the provenance rows, and DEV_MANUAL's one `perft_json` sentence (where `test_perft` reads its assets) still holds, so neither changes. `plan_prose_check.py` bare and with `--prose`, `--citations`, `--touches`, `--gate`, and `tests/test_plan_citations.py`, all exit 0; `git diff --cached --check` clean.

## Why

S385's F6: the three perft fixtures name no source in the tree. The reading traced them, with the terms each source
states, and wrote the trace into its own step file. The release ships the fixtures, and a reader of the tree should
find their origin beside them and not in an audit.

## Order and price

Before S392, which needs every finding of S385 closed or decided. Agent work; the only machine time is the TESTS
gate. With S413 and S414, in any order.

## What was read (2026-12-06)

Three pages: the two F6 names and, in the second round, the forum's terms page. Each was fetched once with a plain
URL and a generic browser User-Agent, nothing in the request naming this project, saved into its own empty folder
under the worktree's gitignored `.tuning/s412/`, never executed, and read with `python3 -I` from another folder. The
coordinator keeps copies, with a `sha256sum` listing and the fetch times, in `.tuning/coord/S412/dl/` (gitignored). A
page's sha256 identifies the copy read on that date. The two TalkChess pages embed a session id, so a later fetch of
either differs in it: the fast check's re-fetch of the post page did, in two lines.

| page | fetched (UTC) | HTTP | sha256 of the saved bytes |
|---|---|---|---|
| https://www.chessprogramming.org/Perft_Results, redirected to https://chessprogramming.org/Perft_Results | 21:32:32 | 200 | `8c6ba8849553f39be1edf5182d5cd10618b90ae7d28a85c41bfff53d17e36741` |
| https://talkchess.com/viewtopic.php?p=508921 | 21:32:33 | 200 | `b0873c20561056f3e6796cf45f437d41fdace8814a12a1da5b1ae35c8a21c7de` |
| https://talkchess.com/ucp.php?mode=terms | 22:05:09 | 200 | `e41aecaf7e98055ea8c561b014b4695a9378fb31b9c6a36614d1c53888f89f99` |

Throwaway scripts, not tracked, compared the files with the pages as printed values; no perft count was computed.
Each number of `perft.json` and `debug_perft.json` against the page's table cell for the same position, depth and
column, thousands separators removed: 315 and 54 equal, none different, 144 `null` cells where the page prints no
column. The FENs against the page's FEN lines: equal except Position 2, where the page omits `0 1`. The 14 entries of
`talkchess_perft.json` against the 28 `FEN perft N = count` lines of post 508921: each equals the first line under
one of its 14 headings, in order. `debug_perft.json`'s entry against `perft.json`'s Kiwipete entry: equal. The
`comments`: none of `perft.json`'s seven occurs on the wiki page. Of `talkchess_perft.json`'s 14, compared as strings
with the heading of the line each entry equals, none is identical, 7 are the heading's words with the letter case
changed and the trailing colon dropped, and 7 are worded differently; the file's one commit, `58f04ba` ("Add more
perft test for debug"), names no source for them, and no other file of the tree at `15a29c9` holds them. The terms
page: the words "copyright" and "copy" do not occur in its text, and the one licence it names is the forum software's
GPL v2.

**Readers of the directory.** By `git grep`, `tests/test_perft.cpp` and `tests/test_movegen.cpp` name their files
(`debug_perft.json` only in a commented-out line), and `tests/bench_movegen.cpp` names the directory in a comment and
carries its own compiled-in table. No CMake glob or copy reaches `tests/assets/` since S324. Four things list the
directory, and none is a test: `adocs/data/S205_check_columns.py`, whose census globs `*.json`, so a `README.md` does
not enter it; `adocs/data/S385_provenance.py`, which lists every tracked path by design and gives the README R127;
`clang-format.sh`, which lists every tracked or untracked file and keeps C and C++ extensions only; and
`tools/gate.sh`, which asks only about untracked or flagged files. A non-JSON file here changes no test's input.

**Where this differs from S385's reading.** (a) F6 says that Stockfish "re-derived the 56 node counts" of
`perft.json` and `talkchess_perft.json`, and `PERFT_NOTE`, the shared note of R009 to R011, said "the counts of
perft.json and talkchess_perft.json re-derived by Stockfish, 56 of 56". The two files hold 63 node counts at depth 1
or deeper and two at depth 0. 56 is the number between depth 1 and each entry's `depth_limit`, which the record
counts as `test_perft`'s "56 layers"; the seven above `depth_limit` were not covered, and two of them are at depth 9,
outside the record's "depths 1 to 8". The record does not list its 56, so which they are is this step's inference.
(b) S205 recounted 23 layers of `perft.json` with python-chess; S385 and accept (2) name only the 2026-08-14 run. The
README names both, since leaving S205 out would make its line between source and run false. (c) `PERFT_NOTE` called
the comments field "this project's" and R011 called its labels "reworded"; 7 of the 14 are the post's heading words,
and the origin of the other 7 is not recorded. (d) R011 gave "14 positions and their perft 6 counts" (by the file, 9
at depth 6, 3 at depth 4, 1 at depth 5, 1 at depth 7) and "all 14 FENs" of the post (the post prints 28 FEN lines,
two under each heading). F6's own text in S385's step file is S385's and is not edited here.

**The provenance rows.** R127 is defined after R126 and before `tests/**` (R064), the only place that both gives it
the next stable id and matches it first; without it R064 covers the README (the script as of `15a29c9`, run on this
step's scratch commit, exit 0). Re-worded in the first round, as the README made them false: R009's and R010's
licence clause "not stated in the tree" and R009 to R011's admitted-by clause "none in the tree". Re-worded in the
second, by the coordinator's ruling, to what the README and the comparison show: `PERFT_NOTE`, R011's origin and
R011's party. R011's licence clause, "not stated, on the page or in the tree", stays: neither the post nor the tree
states a licence for that file. No id and no pin moved except R127's.

**`touches:` is left as written.** It does not name `adocs/data/README.md`, whose row for the script gains one clause
naming R127 in the second round, and it names the `.tsv`, which the amendment below keeps untouched.

## Second round (2026-12-06, after the coordinator's fast check)

The fast check found one false README sentence, which called the `talkchess_perft.json` comments "this project's
wording, not the post's" and `comments` "this project's own", and three strings of the script that the README
contradicted. The coordinator ruled on them, overturned two of the first round's choices (leaving `PERFT_NOTE` as
written, and keeping the downloads only in the worktree), and decided the first round's question to the owner itself:
read the terms page. Changed: the comments sentences, now stating only what the string comparison shows (F1);
`PERFT_NOTE` and R011's origin and party (F2); the forum's terms page, read and quoted; the downloads, copied for the
coordinator; the README's S205 paragraph, which now names the layers and the columns the script compares and says in
one clause that S205's text says "all nine columns" (N1, N2); "perft count" (N3); no README line opening with a
number and a full stop (N4); `adocs/data/README.md`'s clause (N7); the amendment moved to the end of this file (N8);
the readers of the directory listed exactly (N10).

## Amendment, 2026-12-06 (by the coordinator's ruling, before the step started)

Accept (4)'s "its table re-written" cannot hold: `adocs/data/S385_provenance.tsv` names in its first lines the
commit it was read at (`7f54092`), and a table cannot name a commit that contains it. So this step adds the
README's row to `adocs/data/S385_provenance.py`, shows that the script exits 0 on the tree the step leaves, and
does not touch the `.tsv`, which stays the reading at `7f54092` until S385's accept (6) re-runs at the release
commit.
