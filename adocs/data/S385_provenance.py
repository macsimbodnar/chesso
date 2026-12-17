#!/usr/bin/env python3
"""S385: every file a commit tracks, traced to an origin, as a table.

    python3 -I adocs/data/S385_provenance.py                  # HEAD, writes the table
    python3 -I adocs/data/S385_provenance.py --commit 7f54092
    python3 -I adocs/data/S385_provenance.py --list           # also every path and its row
    python3 -I adocs/data/S385_provenance.py --repo DIR --out FILE
    python3 -I adocs/data/S385_provenance.py --commit REL --since 7f54092   # accept (6)

It reads the paths the commit tracks, prints the commit, matches every path
against ROWS below and writes adocs/data/S385_provenance.tsv (or --out): one
row per file read by hand, or a rule that covers many, with the number of paths
each row covers at that commit. `--list` prints every path with the row that
covers it, which is how a rule's files are listed.

The paths are `git ls-tree -r` of the commit: the files `git ls-files` lists
when that commit is checked out with a clean index, gitlinks included
(tests/doctest). ls-tree reads the commit itself, so a dirty index or another
checkout cannot change the answer.

Matching. Rows are tried in order and the first match covers the path, so a
file row placed before a rule takes its file out of the rule. A pattern is a
glob over the whole path: `*` and `?` stop at `/`, `**` does not, `[...]` is a
class. A rule may carry a condition the script checks; the one used here is
`step`: the S-number that opens the file's name must have a step file in
adocs/plan_done, plan_current or plan_todo at the same commit. A refusing row
(`tests/third_party/**`) covers nothing: a path it matches first is refused,
because a vendored file needs a row of its own. Ids are stable: the first
reading's 78 rows keep R001 to R078, rows added later number from R079 wherever
the matching order puts them.

It refuses, exit 1, writing nothing, when:
  - a tracked path matches no row, or a refusing row matches it first;
  - a row covers no path at the commit (stale, or shadowed by a row above it);
  - a pinned row's bytes moved: `pin` is `sha256:<hex>` of the blob, or
    `gitlink:<sha>` of a submodule's commit. A changed pinned file has to be
    read again before its row can stand. Every third-party file and every
    subject S385's accept (2) names is pinned, except five rows naming a party
    in a file this project edits in the ordinary way, where a pin would refuse
    every edit: AGENTS.md, src/openings.cpp, src/bitboard.cpp,
    adocs/testing_strategy.md and the 2026-09-10 audit; src/bb_tables.hpp, F16's
    file, is unpinned for the same reason. Their notes say so, and a planted
    edit to one of them passes by design; so does any file a rule covers (a rule
    reads where a file is, not what it says).
Exit 2 is a usage or git failure. Exit 0 writes the table.

The rows are the reading of S385 (adocs/plan_current/S385_*.md, later
plan_done): findings F1 to F18 are written there with their evidence. A file
added after the commit S385 read is covered by a rule or gets a row of its own
before the release (accept (6)); a rule is never widened to make a new file
pass unread. Exit 0 alone does not discharge (6): a file added under a rule, or
a change to an unpinned file, passes, so the re-run reads `--since 7f54092`,
every path added or changed with its row, and each line is read. Not in the
ctest suite, by S385's excludes: that would make every later commit that adds
a file answer to this table, a decision of its own.

Standard library only; no network.
"""

import argparse
import hashlib
import os
import re
import subprocess
import sys


COLUMNS = ('id', 'kind', 'pattern', 'files', 'origin', 'party', 'version',
           'source', 'licence', 'admitted_by', 'pin', 'finding', 'note')

ROWS = []
NEXT_ID = [1]
LATER_ID = [79]


def row(kind, pattern, origin, admitted_by, party='-', version='-',
        source='-', licence='-', pin='-', finding='-', note='-', cond=None,
        later=False):
    # Ids are stable across versions of this table: the 78 rows of S385's first
    # reading keep R001 to R078 in their order, and a row added later takes the
    # next id from R079 wherever matching order puts it, so an id quoted in a
    # step file or a review keeps naming the same row.
    counter = LATER_ID if later else NEXT_ID
    rid = 'R%03d' % counter[0]
    counter[0] += 1
    ROWS.append(dict(id=rid, kind=kind, pattern=pattern,
                     origin=origin, party=party, version=version,
                     source=source, licence=licence, admitted_by=admitted_by,
                     pin=pin, finding=finding, note=note, cond=cond))


def file_row(pattern, origin, admitted_by, **kw):
    row('file', pattern, origin, admitted_by, **kw)


def rule(pattern, origin, admitted_by, **kw):
    row('rule', pattern, origin, admitted_by, **kw)


def refuse(pattern, origin, admitted_by, **kw):
    # A path a refusing row matches first is refused: a directory where nothing
    # may arrive without a row of its own. It never counts as covering nothing.
    row('refuse', pattern, origin, admitted_by, **kw)


SHREDDER_TERMS = (
    'not stated in the file. Its source page '
    '(https://www.shredderchess.com/chess-features/uci-universal-chess-interface.html, '
    'read 2026-12-06): "The protocol is open and can be used by everyone without '
    'license fees" and "The current specification is available as a free download"; '
    'nothing on copying or redistributing the text; site footer "(c) 2026 by Stefan '
    'Meyer-Kahlen, shredderchess.com"')

CCRL_TERMS = (
    'not stated: https://computerchess.org.uk/ccrl/ and /ccrl/404/ (read 2026-12-06) '
    'carry no terms of use, only "Created in 2005-2013 by CCRL team"')

CCRL_PARTY = 'CCRL (computerchess.org.uk), the CCRL Blitz list'
CCRL_SOURCE = 'https://computerchess.org.uk/ccrl/404/ (tools/ccrl_rating.py LIST_URL)'

# --- the subjects accept (2) names, each its own row --------------------------

file_row(
    'LICENSE',
    'written here: the MIT licence text, the holder named in it',
    'DEC-104 (open source under MIT, and it stays MIT)',
    licence='MIT, "Copyright (c) 2021 Maksym Bodnar"',
    pin='sha256:01d45c0c1ef060d8cb14aa5349a2a18d353f18c5ef155d5438720552817286ec',
    finding='F12',
    note='added in c84c5f6 (2025-02-26), the repository\'s first commit, so the year '
         'predates the repository; no other tracked file names a holder')

file_row(
    'UCI.txt',
    'third party, copied verbatim: the tracked file is the zip member with CRLF '
    'made LF and its last empty line dropped',
    'none: no decision names it',
    party='Stefan Meyer-Kahlen, shredderchess.com; the protocol "developed in 2000 '
          'by Rudolf Huber and Stefan Meyer-Kahlen" (the source page)',
    version='"Description of the universal chess interface (UCI) April 2006"; zip '
            'member engine-interface.txt dated 2006-04-22',
    source='https://www.shredderchess.com/download/div/uci.zip (read 2026-12-06; '
           'zip sha256 966de351..., member sha256 cda40659...)',
    licence=SHREDDER_TERMS,
    pin='sha256:17869e48b6415f4c643ebfa5daca8c78c97f2019e0d822792b27b3950a9b517e',
    finding='F1, F14',
    note='added 9cd4074 (2025-03-16); cited by line from src/chesso.cpp, tests and '
         'documents as "the copy of the protocol this repository ships"')

file_row(
    'books/8moves_v3.pgn',
    'third party, copied byte for byte',
    'DEC-131; books/fetch_book.sh pin table; .gitignore keeps it committed',
    party='official-stockfish/books',
    version='8moves_v3.pgn.zip, member dated 2014-03-09; 34700 games',
    source='https://github.com/official-stockfish/books/raw/master/8moves_v3.pgn.zip '
           '(read 2026-12-06): zip sha256 7e1e9dd1... equals the pin in '
           'books/fetch_book.sh, the member equals this file',
    licence='CC0-1.0: the repository\'s LICENSE is the CC0 1.0 Universal text (read '
            '2026-12-06); MANUAL.md and books/fetch_book.sh say the same',
    pin='sha256:5835239f88cc2c7511b177c32392a69f3ede21819cf0616f80a7f907cd21d17e',
    finding='F2',
    note='every game\'s headers read White "Stockfish", Black "Stockfish", Result '
         '1/2-1/2, Date 2013.11.02 to 2013.11.04')

file_row(
    'src/openings.bin',
    'generated here: build/tools/make_book build books/8moves_v3.pgn --out '
    'src/openings.bin (DEV_MANUAL.md); first built b00371e (S146), rebuilt '
    '9f3d98d (S175)',
    'DEC-131; DEC-130 (embedded raw); DEC-121 (the key)',
    party='input: books/8moves_v3.pgn (R003)',
    licence='the input is CC0-1.0',
    pin='sha256:77f47f1bd184df6d1e6be539c354b526558d2e4970c6dc565c5ea53e5db06b58',
    finding='F2',
    note='sha256 as MANUAL.md states it; DEC-131\'s 3b89a4ad... is the S146 build')

file_row(
    'tests/doctest',
    'third party, a gitlink: no upstream byte is in this tree, a recursive '
    'checkout fetches them',
    'none: books/fetch_book.sh\'s inventory comment names it; no decision',
    party='doctest (Viktor Kirilov)',
    version='v2.4.11, commit ae7a13539fb7 (the tag ref at api.github.com, read '
            '2026-12-06)',
    source='https://github.com/doctest/doctest.git (.gitmodules since S413; read '
           '2026-12-06: its tag v2.4.11 listed there with no key, commit ae7a135; until '
           'S413 the SSH URL git@github.com:doctest/doctest.git, F7)',
    licence='MIT: the submodule\'s LICENSE.txt, "Copyright (c) 2016-2023 Viktor '
            'Kirilov", byte-identical to upstream\'s at that commit; doctest.h says the '
            'library "is heavily influenced by Catch" (BSL-1.0) and "The expression '
            'decomposing templates are taken from lest" (BSL-1.0); scripts/cmake/*.cmake '
            'are BSD-3-Clause (CMake); the logo is CC BY 4.0 (its README.md)',
    pin='gitlink:ae7a13539fb71f270b87eb2e874fbac80bc8dda2',
    finding='F7')

NLOHMANN_PARTY = 'JSON for Modern C++ (Niels Lohmann)'
NLOHMANN_VERSION = ('3.11.3, commit 9cca280a4d0c, the tag v3.11.3 at api.github.com '
                    '(read 2026-12-06)')
file_row(
    'tests/third_party/nlohmann/json.hpp',
    'third party, copied byte for byte: equal to single_include/nlohmann/json.hpp at '
    '9cca280 on raw.githubusercontent.com (read 2026-12-06)',
    'tests/third_party/nlohmann/THIRD_PARTY.md; S229; DEC-207 (neighbouring); no '
    'decision of its own',
    party=NLOHMANN_PARTY, version=NLOHMANN_VERSION,
    source='https://github.com/nlohmann/json',
    licence='MIT: LICENSE.MIT beside it; 45 SPDX-License-Identifier tags, all MIT',
    pin='sha256:9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6',
    finding='F8',
    note='THIRD_PARTY.md\'s sha256 holds; used by the tests only, nothing in src/')

file_row(
    'tests/third_party/nlohmann/LICENSE.MIT',
    'third party, copied byte for byte: equal to LICENSE.MIT at 9cca280 (read '
    '2026-12-06)',
    'tests/third_party/nlohmann/THIRD_PARTY.md; S229',
    party=NLOHMANN_PARTY, version=NLOHMANN_VERSION,
    source='https://github.com/nlohmann/json',
    licence='MIT, "Copyright (c) 2013-2022 Niels Lohmann"',
    pin='sha256:86b998c792894ccb911a1cb7994f7a9652894e7a094c0b5e45be2f553f45cf14',
    finding='F8')

file_row(
    'tests/third_party/nlohmann/THIRD_PARTY.md',
    'written here (S229): version, commit, URL, licence and sha256 of the two files '
    'beside it, every statement checked by S385',
    'S229; DEC-207 (neighbouring)',
    pin='sha256:a570011bf3d8f7a3898f8b996ce8fc35ec64a8938836cf35d8adb9ed46449c2c',
    finding='F8')

PERFT_NOTE = ('FENs and node counts; of the 63 node counts at depth 1 or deeper in perft.json '
              'and talkchess_perft.json, Stockfish re-derived 56 '
              '(adocs/audit/2026-08-14_test_review.md, "56 of 56"), by the README\'s reading '
              'those up to each entry\'s depth_limit; S205 recounted 23 layers of perft.json '
              'with python-chess; debug_perft.json was in neither run; enable and depth_limit '
              'are this project\'s fields, and the README (R127) describes the comments file by '
              'file')
file_row(
    'tests/assets/perft_json/perft.json',
    'third-party facts in a format written here: the positions and per-depth counts '
    'of the Chess Programming Wiki\'s Perft Results',
    'no decision; tests/assets/perft_json/README.md (R127) names the source; added '
    '8c7d0d6 (2025-03-10)',
    party='Chess Programming Wiki, Perft Results (positions 1 to 6 and 4 mirrored)',
    source='https://www.chessprogramming.org/Perft_Results (read 2026-12-06); the '
           '2026-08-14 test review diffed the columns against it',
    licence='not stated in the file, quoted in the README beside it (R127); the wiki\'s '
            'footer: "licensed CC BY-SA 3.0 by its contributors"',
    pin='sha256:1b270d7bc7f8d6b790a0da6124412c54f37aedf4d7fb9b2a66eb5d9f0ccfef14',
    finding='F6', note=PERFT_NOTE)

file_row(
    'tests/assets/perft_json/debug_perft.json',
    'third-party facts in a format written here: Kiwipete and its counts',
    'no decision; tests/assets/perft_json/README.md (R127) names the source; added '
    'f2f80b5 (2025-05-02)',
    party='Chess Programming Wiki, Perft Results, position 2 (credited there to Peter '
          'McKenzie)',
    source='https://www.chessprogramming.org/Perft_Results (read 2026-12-06)',
    licence='not stated in the file, quoted in the README beside it (R127); the wiki\'s '
            'footer: CC BY-SA 3.0',
    pin='sha256:45aeeb9e66a48e2a37f5176ec36114950189a9421f31f5869635dd54d740f041',
    finding='F6', note=PERFT_NOTE)

file_row(
    'tests/assets/perft_json/talkchess_perft.json',
    'third-party facts in a format written here: 14 positions with one node count each, '
    '9 at depth 6, 3 at depth 4, 1 at depth 5 and 1 at depth 7; of the 14 comments, 7 are '
    'the post\'s heading words with the letter case changed and the colon dropped, 7 are '
    'worded otherwise, their origin not recorded',
    'no decision; tests/assets/perft_json/README.md (R127) names the source; added '
    '58f04ba (2025-03-12)',
    party='TalkChess user "mar", whose profile on the page reads "Full name: Martin '
          'Sedlak"; post 508921, 2013-02-24 15:40 UTC, thread 47318 "A few positions to '
          'test movegen": 28 lines "FEN perft N = count", two under each of 14 headings; '
          'the file holds the first line under each',
    source='https://talkchess.com/viewtopic.php?p=508921 (read 2026-12-06)',
    licence='not stated, on the page or in the tree',
    pin='sha256:b36ac313edee84493bdc5ba439b8ad3a9518323a976bd6e202dba51c38ae56aa',
    finding='F6', note=PERFT_NOTE)

RAMPART = [
    ('castling', '7ee3348a6da60b658b3578c33db7daf6a858b262b9afe83198fc8c952cc78a9a'),
    ('checkmates', '908db92587ce8e93e340e9575f08f4e6b573c9945b173304bef7fba83a0fc105'),
    ('famous', '947188b72cd9642aec8d7d9238e665d20565254bb1f6fd9234ed250d71ed4286'),
    ('pawns', '60f080450667a7da3dc159d4efde7e1ae4e1825bbb62517c66a6f9d09069ca2c'),
    ('promotions', 'a03beb080ac50daf64d55dbf8048150337ef35db007c8388585027681b00e352'),
    ('stalemates', 'a23c81408ba233582229925d555c2f6f728ae9969615e56c5ace39486e7094a0'),
    ('standard', '6fc3a1050e298b3049d75f1c6fc00f65aa4d6ddc2623a3822a7d368dc04e62ea'),
    ('taxing', '8048462fae2c29692b9f02faaf424a505c8e58cd91fd86e50875a83913e92fe5'),
]
# S427 moved the eight rows and their pins to upstream's MIT files; S385 read the
# bytes of 703e7dc80cf0, copied 2025-03-05 (8ba815f) while upstream stated no licence.
for name, digest in RAMPART:
    file_row(
        'tests/assets/test_jsons/%s.json' % name,
        'third party: upstream\'s bytes at commit b88859772f35 (2026-03-31), fetched '
        '2026-12-17 by S427; from 2025-03-05 (8ba815f) until S427 the bytes of 703e7dc80cf0 '
        '(2024-10-23), when upstream stated no licence',
        'DEC-411 (6), S427: tests/assets/test_jsons/README.md names the commit and each '
        'file\'s sha256 and quotes upstream\'s licence text',
        party='rampart (Mark Schnitzius)',
        version='b88859772f35973d28b27fa4f7dbeeda5e09d6b5',
        source='https://github.com/schnitzi/rampart src/main/resources/testcases/'
               '%s.json at b88859772f35 (read 2026-12-17)' % name,
        licence='MIT, "Copyright (c) 2025 Mark Schnitzius": upstream\'s LICENSE at '
                'b88859772f35 (added in eb9e2bcf74, 2025-11-03), its text quoted in '
                'tests/assets/test_jsons/README.md',
        pin='sha256:' + digest,
        finding='F4')

file_row(
    'tests/assets/test_jsons/README.md',
    'written here (5fafe26, 2025-03-05; rewritten by S427): the fixtures\' source, commit, '
    'URL and sha256s, and upstream\'s MIT licence text quoted whole',
    'git history; S427, DEC-411 (6)',
    party='the quoted licence text: rampart (Mark Schnitzius)',
    licence='the quoted text is upstream\'s MIT notice, which the licence requires in '
            'every copy',
    pin='sha256:ed479512660ec74d2fe6604746a9e5371e2775812fee65d7c6cf3ecba141c49f',
    finding='F4')

file_row(
    'tests/assets/bare_fen_relay_session.txt',
    'generated here by adocs/data/S272_relay_session.py from a recorded fastchess '
    'session and two tracked PGNs (its header says how)',
    'S272',
    pin='sha256:a2d34932f1bc09ea8067ddb82531e4b0d187959a03ddab47a6e59a81b6f7695f')

file_row(
    '.vscode/c_cpp_properties.json',
    'written here: editor configuration (2029cd5, 2025-03-17)',
    'git history',
    pin='sha256:245711cd1b990c7e1c5746493ecbbcc8196a5d4e56a09a9678eff7da30de5035')
file_row(
    '.vscode/launch.json',
    'written here: debugger configurations (2029cd5, 2025-03-17; last 379981d, S227)',
    'git history',
    pin='sha256:ae8a6c4555ef9c9d3844d5b6c6a949223ca978725d36c2cbb71da37c6e144435',
    note='its first three comment lines are VS Code\'s generated template text')
file_row(
    '.vscode/settings.json',
    'written here: CMake Tools pointed at build-debug, a spelling word list, file '
    'associations',
    'DEC-052',
    pin='sha256:babdd0d6b653c236bb5f5bcdb1a831140da8d00d53ec2471c9c0dbb05901e268')

# The CCRL list extracts accept (2) names, and the smaller ones beside them.
file_row(
    'adocs/data/S152_ccrl_windows_2026-11-28.tsv',
    'generated here from third-party data: 433 rows of the CCRL Blitz list (name, '
    'Elo, error, games) in S152\'s windows, with S152\'s own class and family columns',
    'S152\'s step file; adocs/data/README.md',
    party=CCRL_PARTY, version='computed 2026-11-28', source=CCRL_SOURCE,
    licence=CCRL_TERMS,
    pin='sha256:cb39686f41fb45b3af7f598b4a535f7c991aee7d57f563dd9021ece9613e04ff',
    finding='F3')
file_row(
    'adocs/data/S264_ccrl_blitz_band_2026-10-12.tsv',
    'generated here from third-party data: 466 rows of the CCRL Blitz list (rating, '
    'plus, minus, games, name), every 1CPU entry rated 2840 to 3210',
    'S264\'s step file; adocs/data/README.md',
    party=CCRL_PARTY, version='computed 2026-10-10, read 2026-10-12',
    source='https://computerchess.org.uk/ccrl/404/rating_list_all.html (its header)',
    licence=CCRL_TERMS,
    pin='sha256:f5d63fa09ee22c4b9d27e10071a23502d7a40ecc3c8eeff7801605f56d919be0',
    finding='F3')
file_row(
    'adocs/data/S375_ccrl_window_2026-11-28.tsv',
    'generated here from third-party data: 447 rows of the CCRL Blitz list (name, '
    'Elo, error, games) in S375\'s window, with S375\'s own class, distance and status',
    'S375\'s step file; adocs/data/README.md',
    party=CCRL_PARTY, version='computed 2026-11-28', source=CCRL_SOURCE,
    licence=CCRL_TERMS,
    pin='sha256:a8185b52ee0b35dcd264f0f0d824d2c56f823504f4fe480b612827fe24e16f27',
    finding='F3')
for path, digest, what in (
        ('adocs/data/rating_2026-08-18_ccrl_blitz.md',
         '02b376cd62caac5ad8a403fbe0d7ab7d3dbd30503404ffda75182c377f0fe576', 'S087'),
        ('adocs/data/rating_2026-08-18_S088_ccrl_blitz.md',
         'd6bfa472b2c761798afc5e8cefe68141ff4d3bcc77db97429486d9c6c8af1b07', 'S088'),
        ('adocs/data/rating_2026-09-27_S240_ccrl_blitz.md',
         'f9319688e8a15c7605813e9c0442e91d08f3185216bcd35103454d57ddb507b2', 'S240')):
    file_row(
        path,
        'written here: %s\'s rating report; quotes the CCRL Blitz rating and error of '
        'each of its four or five anchors' % what,
        '%s\'s step file' % what,
        party=CCRL_PARTY, source=CCRL_SOURCE, licence=CCRL_TERMS,
        pin='sha256:' + digest, finding='F3')
for path, digest, what in (
        ('adocs/data/S152_candidates.tsv',
         '5d717612dc3d5d827c61a62f632cc7145e11096ff80c14ba1b4d24f5427978db',
         'S152\'s 52 candidate rows: CCRL name, Elo, error, games, and S152\'s verdict, '
         'licence and evidence columns'),
        ('adocs/data/S152_anchor_ratings_2026-11-28.tsv',
         'd17d732623917eab7a2f7b860fe06aa5268e8443528a153669ed076840b413b6',
         '18 anchors\' CCRL ratings and errors'),
        ('adocs/data/S267_anchor_ratings_2026-10-12.tsv',
         'd0803e452404ab94d8a323e65ff1ede95585b33fdfcc0ad0f90a6463ea1c34bb',
         '7 anchors\' CCRL ratings and errors'),
        ('adocs/data/S264_anchors.md',
         'b3bcd37ab9048482abda96103ef19349c431f836845cf8172efdbb049347bafe',
         'S264\'s anchor choice; quotes CCRL entries, and names lines of two anchors\' '
         'source read to configure their binaries (F15)'),
        ('adocs/data/S181_lynx_bands.md',
         '2de6303019b3b366332928d75f627ca2044289d7ee5600f5e32c538f4ab4aa41',
         'Lynx releases banded by their CCRL ratings')):
    file_row(
        path, 'written here: ' + what,
        '%s\'s step file; adocs/data/README.md' % path.split('/')[-1][:4],
        party=CCRL_PARTY, source=CCRL_SOURCE, licence=CCRL_TERMS,
        pin='sha256:' + digest,
        finding='F3, F15' if path.endswith('S264_anchors.md') else 'F3')

file_row(
    'adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md',
    'written here (2026-11-01): a literature note; it quotes third-party texts with '
    'their sources; the passages that quoted or paraphrased prompts it labels "[P2] '
    'prompt from a third-party extraction or leak, provenance unverified" were removed '
    'at S428',
    'DEC-341 (the comment study\'s sources kept); DEC-411 (5)',
    party='various: vendor documentation, agent prompts published by their vendors, '
          'rule files of public repositories, papers and blogs',
    licence='not stated for the quoted texts',
    pin='sha256:a799a328915369739e9dfa6b57fe107526dbf5bd2df13bb19ad86f7e92fac44c',
    finding='F11')

# --- added by S385's second reading (2026-12-06): ids from R079 --------------------
# Files under R077 and R078 that hold CCRL list ratings as rows, each named (F3):
# the anchor tables, preflights and reports, with rating and interval ...
for name, digest in (
        ('S087_rated1_report.txt',
         'd5d90b530d2e5996e3beadcd3649068d9f43c13e87db09092bbfc52a184cf922'),
        ('S087_rated2_report.txt',
         'e9589cbeac72eb32fee2de68d13c22a92d83f33ce1aa9d2222ede1f1c79207ab'),
        ('S152_gauntlet_anchors.tsv',
         'b6a977cd85f9ec9695377a10b22212d3df87fcf0a19d121776506e13112e9f86'),
        ('S152_gauntlet_preflight.txt',
         'b184c073360571a969d032d01a033564434f4a9d52530a7eeb351da40f189ca1'),
        ('S152_gauntlet_report.txt',
         'c3e94dee731216274b067fe8ce125cd189f206ac53c7a4005dd386d29281e476'),
        ('S152_second_anchors.tsv',
         'b6a977cd85f9ec9695377a10b22212d3df87fcf0a19d121776506e13112e9f86'),
        ('S152_second_preflight.txt',
         '60ded1c2ef9cdb672ee1101578a0e2dc837fe1dd60892e89c5e31120936d171b'),
        ('S152_second_report.txt',
         '7da7e2b7e479a72171a2c1a732bc2ad37cede66de2a1411b35779e2d8e87bfdc'),
        ('S240_rating_anchors.tsv',
         'ea3a243b2c4a642d7c5799f499a819ec395e5d83d75674d278f38dcd5fdc2688'),
        ('S240_rating_report.txt',
         'e3819d8b3c06d7938ce4442d72d59cd38d9530082da2f3cd0443e39dcfef6eff'),
        ('S267_gauntlet_anchors.tsv',
         '7bfe8f1cade295a910358ab2dc798bc90daa697205d6b6128a1e38e4355405db'),
        ('S267_gauntlet_preflight.txt',
         '16d23e0de1c30ee258fae517a959c65851bf2cf600de0abb7ab686a699a8fbac'),
        ('S267_gauntlet_reading.txt',
         '27c026fd3b88e324e1a8013e5b3b2ada9195670c53ab4e7b87d03b010863ad3c'),
        ('S267_gauntlet_run1_VOID_preflight.txt',
         'e99a7dc1b33e3dc4535b228b1cc326dd2456ca4e4d88438f6a44ad7bf9516f64'),
        ('S375_ext_10_anchors.tsv',
         '22d9eb85bead07e279dfc852deb22f283908b69955689278f3b7fcf4235ec74b'),
        ('S375_ext_10_report.txt',
         '89cae2f0d8fa7728d4d0341f3e32dc86c1461695dfd7d118bd3d935776aa9443'),
        ('S375_ext_30_anchors.tsv',
         '22d9eb85bead07e279dfc852deb22f283908b69955689278f3b7fcf4235ec74b'),
        ('S375_ext_30_report.txt',
         '0794c723bbeabecb4ee4cb3a6d66d26d0dba783dc6804f75bea78c98f7ebcf2e'),
):
    file_row(
        'adocs/data/' + name,
        'generated or written here by the step its name opens with; holds rows of its '
        'anchors\' CCRL Blitz ratings and intervals, quoted as data',
        'that step\'s file; adocs/data/README.md; AGENTS.md DATA',
        party=CCRL_PARTY, source=CCRL_SOURCE, licence=CCRL_TERMS,
        pin='sha256:' + digest, finding='F3', later=True)
# ... and the readings, probes and one script that carry an anchor's list rating.
for name, digest in (
        ('S375_ext_10_pooled_report.txt',
         '5c101ef4b2a86cd4b6cacb4cb120f90880f8aad5ca80005bc5e7c7e69b53141e'),
        ('S375_ext_30_pooled_report.txt',
         '639c5fd8da428838efa6980365df47f816cf18e74cfdaac1d8ae380a50f7cabd'),
        ('S380_e1_nine.txt',
         '28f8d6174473fdae706bf659f036548c89ccc9b778d26e3fc23f06410c2fa68c'),
        ('S380_e1_sixteen.txt',
         '9b44453f10a1b8f7ff4c6b1021e2fd14828578b868dce73103f451fbd83ed376'),
        ('S380_causes.py',
         '202e72ff1f9a46408f86457eb8d7d01d1cb84d8e92d03c5e04bf64e51d9af36e'),
        ('S152_probe_fabchess.txt',
         '1ddd72797fce7721d9f8f903b2de17fa1b0dd09a48d6a9dca05f9d3594eff729'),
        ('S152_probe_nawito.txt',
         'd22827ad454692f2f9c5987f90ae42afa55f94049175d678a2be88070ce9c0e2'),
        ('S152_probe_puffin.txt',
         'ab104746ea12e6a3a754ff4aa23bc97e1afad9f5867ad02cf713c6a3c5ac33d2'),
        ('S375_probe_altair-3.0.0.txt',
         'a0fa366be093ca93a6c8c4faf38e114d83daf30df294e762d657ce36ea5aa51a'),
        ('S375_probe_bread-1.6.0.txt',
         '6bbf3acf673583286a46508b56d1441825a747b5ebefd730578d4d1879e19707'),
        ('S375_probe_counter-3.7.txt',
         '1664d8cf3bef4c2d4ff60a2161d9a1f181374b33ea024f3f2c08a79e45f224a7'),
        ('S375_probe_drofa-3.1.0.txt',
         'd4af0ff04ebd5d68071a5065199a2d8fb7076287f8bc084d251587075474651b'),
        ('S375_probe_inanis-1.5.0.txt',
         '8c49d17065433bb41f686d34b7023817d184df64d15d4e621acb46c92899cb46'),
        ('S375_probe_marvin-3.5.0.txt',
         '29c8f664a48f4ff1a8c3fd79bbf68d12937e36d29607234b81c312a851c4972d'),
        ('S375_probe_monolith-2.txt',
         '4023c7b18719ee673b338228200338888a432d7c84f2e69e2a41a196e3487318'),
        ('S375_probe_topple-0.7.5.txt',
         '60f59891b79b0160b002fe30845040e9941134d40c8d4023d1fb1c658f3518bb'),
):
    file_row(
        'adocs/data/' + name,
        'generated or written here by the step its name opens with; carries anchors\' '
        'CCRL Blitz list ratings ("list NNNN", "anchored on ... (CCRL ...)", or a '
        'constant list) beside what was measured here',
        'that step\'s file; adocs/data/README.md; AGENTS.md DATA',
        party=CCRL_PARTY, source=CCRL_SOURCE, licence=CCRL_TERMS,
        pin='sha256:' + digest, finding='F3', later=True)
file_row(
    'adocs/data/S217_handcrafted_gap.md',
    'written here: S217\'s study of hand-crafted engines; a table of engines with their '
    'CCRL Blitz ratings and games',
    'S217\'s step file; adocs/data/README.md',
    party=CCRL_PARTY, source=CCRL_SOURCE, licence=CCRL_TERMS,
    pin='sha256:4c70121b5cefa0d89196afd06437adf96f7e7e45983038afa780da48f42b638c', finding='F3', later=True)
file_row(
    'adocs/data/2026-09-04_plan_review_literature_check.md',
    'written here: the 2026-09-04 review\'s claim check; quotes CCRL list entries (A1, '
    'A3, A8), and records reading other engines\' source files to confirm feature '
    'claims (A2, A6, A9 to A11, A15, its inventory line) and Stockfish PR #2401\'s '
    'diff comments (A17)',
    'adocs/audit/2026-09-04_plan_review.md; adocs/data/README.md',
    party=CCRL_PARTY + '; the engines whose source it read',
    source=CCRL_SOURCE, licence=CCRL_TERMS + '; the engines\' licences not read by S385',
    pin='sha256:222c88bb137a1bbfc20fd22eb615de570c2a8e517236c83feb87ffcc0111cc0d', finding='F3, F15', later=True)
file_row(
    'adocs/data/S181_lynx_prs.tsv',
    'written here from a third party\'s public record: 20 rows of another engine\'s '
    'pull requests (number, merge time, title), the titles that project\'s text',
    'S181\'s step file; adocs/data/README.md',
    party='Lynx (its GitHub pull requests)',
    licence='not stated in the file; not read upstream by S385',
    pin='sha256:090d1e499de06f2efe5cad97f1a43ec1edaa0af0fd46b26982a353eb44f6a1dd',
    note='evidence of what another project measured (DEC-019); no number seeds anything '
         '(DEC-105)', later=True)
for name, digest, book in (
        ('S105_calibration_after.pgn', '6fc9913efff920c22a935560913d0cbcc51d30ab3a5221fb645bc443b811e686', 'UHO_Lichess_4852_v1.epd'),
        ('S198_calibration.pgn', '95729795bad94cd7191f059bebdd9fc5a99815dbd4315496e28dc66ee594b787', 'UHO_Lichess_4852_v1.epd'),
        ('S219_aa_calibration.pgn', 'c767be1c06463163905b85eb132e689d428a28f68f3d9ec9cf645891c0d79851', 'noob_3moves.epd')):
    file_row(
        'adocs/data/' + name,
        'generated here: 1000 games of chesso against itself, each from a FEN tag: 500 '
        'distinct start positions of ' + book,
        'that step\'s file; DEC-182, DEC-189; adocs/data/S219_book_survey.md',
        party='official-stockfish/books, ' + book,
        licence='the book: CC0-1.0, as official-stockfish/books\' LICENSE states (S146; '
                'S219\'s survey); the survey also records that the UHO books\' author '
                'states "(C) 2024 Stefan Pohl" and no usage licence, and reads the CC0 '
                'redistribution as the source',
        pin='sha256:' + digest, later=True)
file_row(
    'adocs/comment_study.md',
    'written here (DEC-335, DEC-341): the comment study\'s report; the [P2] prompt text '
    'it quoted or paraphrased, labelled "prompt da estrazione di terzi, provenienza non '
    'verificata", was removed at S428',
    'DEC-335, DEC-341, DEC-411 (5)',
    party='the quoted texts\' owners, as their vendors and authors publish them',
    licence='not stated for the quoted texts',
    pin='sha256:ad3e3b7d4f07de55a26a05594815f25b218eeecd7eea0626e262dda18ef65fa2', finding='F11', later=True)
file_row(
    'adocs/testing_strategy.md',
    'written here: the testing strategy; quotes two items of Stockfish source (an option '
    'line of engine.cpp, a comment of timeman.cpp) and links that engine\'s search.cpp and '
    'Arasan\'s unit.cpp as what was read',
    'AGENTS.md "Keep the memory current"; DEC-017',
    party='the engines whose source it quotes or links',
    licence='not read by S385',
    finding='F15',
    note='unpinned by design: a living document this project edits, so a blob pin would '
         'refuse every ordinary edit; a planted edit passes', later=True)
file_row(
    'adocs/audit/2026-09-10_adversarial.md',
    'written here: the adversarial audit; quotes four lines of the tutorial engine\'s '
    'bbc.c as evidence (its F01) and records a shingle comparison against it (Part A)',
    'AGENTS.md "Review and audit"',
    party='the quoted lines: the tutorial engine, GPL-3.0 by the audit\'s own F01 (the '
          'GitHub API)',
    licence='GPL-3.0 for the four quoted lines, as the audit states it',
    finding='F15, F5',
    note='unpinned by design: an audit report\'s Status lines move by AGENTS.md\'s rule, '
         'so a blob pin would refuse that; a planted edit passes', later=True)
for name, digest, what in (
        ('S186_block_three_enrichment.md', '06549da2398224a756ca4f9a2a11c4d688fab1245681901d56906b029cb62e80',
         'records that S121\'s mobility-area term "is Stash\'s, from its evaluate.c and '
         'changelog"'),
        ('S188_check_extension_in_loop.md', 'c04f8e89bc8d5b8b237cce574e798b1144f91f96e8fd9097356dbfaf53d0b060',
         'records reading Ethereal\'s master search.c'),
        ('S375_anchors_past_the_nine_for_the_interval.md', '0efcce78ad11dbdc10cb187ae91ed4e1752f8eeac720107f68808cf804b4370c',
         'builds anchors from their source and names their files in build errors'),
        ('S152_rating_checkpoint_after_search_block.md', '4e71119627d77f723535fc6229ef239347727ab8b278f5c45b1fd0eb386c56b6',
         'builds anchors from their source and names a file in a build error')):
    file_row(
        'adocs/plan_done/' + name,
        'written here: a finished step; ' + what,
        'AGENTS.md "The plan"',
        party='the engines it names' + (
            '; it also holds tables of CCRL rows (F3)'
            if name.startswith(('S152_', 'S375_')) else ''),
        licence='not read by S385',
        pin='sha256:' + digest,
        finding='F15, F3' if name.startswith(('S152_', 'S375_')) else 'F15', later=True)

# --- the root -------------------------------------------------------------------

file_row('README.md', 'written here, by hand, by the repository owner',
         'CLAUDE.md and AGENTS.md DOCS; DEC-017, DEC-001')
file_row('AGENTS.md',
         'written here above a template: the part above "## Project rules" is the '
         'moltke v1 template byte for byte, the project rules below it are this '
         'project\'s',
         'DEC-109 (the v1 migration); DEC-001',
         party='moltke (the workflow plugin), v1 template',
         licence='not stated in the tree',
         finding='F9',
         note='unpinned by design: the project rules below the template change by '
              '/moltke:rules and by decision, so a blob pin would refuse every ordinary '
              'rules change; a planted edit passes')
file_row('.cursor/rules/moltke.mdc',
         'written by moltke\'s init (b6ef5c4, 2026-08-09): a pointer to AGENTS.md, no '
         'rules of its own',
         'DEC-001, DEC-109',
         party='moltke (the workflow plugin)',
         licence='not stated in the tree',
         pin='sha256:a01161033eba7cf5683f8547c6ac9846804b55b0b2205d69a64d1a039b47956d',
         finding='F9')
for path, admitted in (
        ('CLAUDE.md', 'DEC-013, DEC-104'),
        ('DEV_MANUAL.md', 'DEC-001, DEC-017'),
        ('MANUAL.md', 'DEC-001, DEC-017'),
        ('TOOLCHAIN.md', 'DEC-017 (CLAUDE.md and TOOLCHAIN.md keep their roles)'),
        ('CMakeLists.txt', 'git history'),
        ('build_release.sh', 'S104 (profile-guided build); git history'),
        ('clang-format.sh', 'git history'),
        ('fastchess.sh', 'CLAUDE.md, measurement rule 3; git history'),
        ('rating.sh', 'S087, DEC-067'),
        ('test_uci.sh', 'git history'),
        ('references.tsv', 'S087, DEC-068, DEC-069'),
        ('.clang-format', 'git history'),
        ('.clang-format-ignore', 'S404'),
        ('.gitignore', 'DEC-235 (what stays out of the tree)'),
        ('.gitmodules', 'git history; names the one submodule, R005')):
    file_row(path, 'written here', admitted)
file_row('books/fetch_book.sh',
         'written here: fetches and verifies the fetched books; carries the bundling '
         'inventory comment',
         'S219, DEC-189; S229 (the inventory)',
         finding='F14',
         note='its comment says the repository bundles nothing whose licence is '
              'unstated')

# --- src/ -------------------------------------------------------------------------

file_row('src/openings.cpp',
         'written here; carries polyglot_randoms[781] verbatim from the Polyglot book '
         'format description, cited at the array',
         'DEC-121 (format-defining specification; the page disclaims copyright on the '
         'table; compared element by element 2026-09-02)',
         party='the table: the Polyglot format description at '
               'https://hgm.nubati.net/book_format.html',
         licence='the table: the page says it "cannot be covered by copyright" (DEC-121; '
                 'not re-read by S385)',
         note='unpinned by design: engine code this project edits; a planted edit passes')
file_row('src/bb_tables.hpp',
         'written here, in part on the bitboard branch: the 128 magics generated by '
         'tools/magic_gen magics --seed 20260904 (S179); the attack tables and the three '
         'tables S211 replaced derived at compile time from the square geometry (S211); '
         'the five pawn masks -- file_masks, rank_masks, isolated_file_masks, '
         'passed_w_pawns_masks, passed_b_pawns_masks -- derived at compile time from the '
         'same geometry (S411), where the bitboard branch had typed their 320 values '
         '(b5ebd83 and 839eae9, both 2025-05-20)',
         'S179, DEC-132 (magics); S211, DEC-170 (the derived tables); S411 (the five pawn '
         'masks, compared equal to the 320 typed values before they went)',
         finding='F16, F17, F5',
         note='the S211 header at the top of the file says every table that is not a magic '
              'is derived; true since S411, which derived the five F16 names (F17). Unpinned '
              'by design: engine code this project edits; a planted edit passes')
file_row('src/bitboard.cpp',
         'written here; project_random_next is splitmix64 transcribed from its '
         'public-domain reference implementation; the Zobrist keys are drawn from it',
         'S179 (splitmix64, seed form (a)); S203, DEC-139 (the keys)',
         party='project_random_next: Sebastiano Vigna, https://prng.di.unimi.it/splitmix64.c',
         licence='project_random_next: public domain, the dedication quoted in place',
         finding='F10, F5',
         note='unpinned by design: engine code this project edits; a planted edit passes. '
              'tests/test_search.cpp writes the same generator out twice more (F10)')
file_row('src/eval_tables.hpp',
         'written here; piece values and piece-square tables fitted by tools/tuner over '
         'chesso self-play: since d011b158 S126\'s T0 fit, tools/tuner built at f75e546 '
         'over 6064697 qs-leaf rows of 132716 games of S122\'s corpus at 100000 nodes a '
         'move, less DEC-373\'s games and DEC-381 (4)\'s (adocs/data/S126_l2_filter.txt, '
         'adocs/data/S126_refit.sh CORPUS_COMMAND), K 1.3083 fitted at the start and held '
         '(adocs/data/S126_l2_k.log), LAZY_EVAL_MARGIN 300 (src/search_params.hpp), '
         'held-out error 0.081218 before and 0.079386 at the best epoch on S122\'s fixed '
         'set\'s qs view less DEC-381 (4)\'s games, the tuner\'s smooth score (S126\'s step '
         'file, adocs/data/S126_close_short.log)',
         'DEC-016, DEC-105, DEC-371, DEC-387, DEC-406; accept (4) of S385',
         finding='F18',
         note='first written by hand from positional principles, fitted since S028; from '
              'S083 to d011b158 S083\'s fit on S082\'s pool, the queen re-anchored by '
              '.tuning/reanchor.py (DEC-304, DEC-307); T0\'s header (fit.hpp, sha256 '
              '858d3a65...) is under .tuning/, not tracked, and its stamp\'s engine f75e546 '
              'and corpus sha256 8edc7167... are in adocs/data/S126_l2_k.log. '
              'phase_value {0, 1, 1, 2, 4, 0}, summing to '
              'GAME_PHASE_MAX 24, is unfitted and no origin is stated for it anywhere: '
              'written as phase_values by 97e1273 (2026-08-08, S009), moved here by '
              '2fcb15b (2026-08-09) (F18)')
file_row('src/evaluation.cpp',
         'written here; the live weights fitted by tools/tuner over chesso self-play '
         'corpora, mop-up by SPSA on chesso\'s games, each from zero, the identity or this '
         'project\'s earlier fit; unfitted and at zero: tempo (since 807091f, S027), '
         'doubled-by-file and backward-by-rank (b5f133c, S125), the king-safety defenders '
         '(b62becb, S122), outposts and space (c41996f, S102); every endgame-scale cell at '
         'the identity F = 128 (96b70fc, S124)',
         'DEC-016, DEC-084, DEC-105, DEC-134; accept (4) of S385',
         finding='F5')
rule('src/**',
     'written here: the owner\'s master and bitboard branches, inherited (CLAUDE.md), '
     'and this branch\'s work',
     'CLAUDE.md ("This branch inherits exactly three things from bitboard"); DEC-013, '
     'DEC-016',
     finding='F5',
     note='3833 of 22904 src/ lines at 7f54092 were last touched on the bitboard branch '
          'and 276 before it (plain git blame, src/openings.bin aside); with -w -M -C, '
          '3948 and 509')

# --- the rest of the tree, by rule ---------------------------------------------------

rule('.tuning/*.py',
     'written here: the fit helpers .gitignore keeps tracked (!.tuning/*.py)',
     'S083, S121 (verify_fit.py); DEC-307 (reanchor.py)')
rule('cmake/*.cmake', 'written here', 'S104 (pgo.cmake); git history')
refuse('tests/third_party/**',
       'refused: the vendoring directory; a file here is third-party code and needs a '
       'file row of its own, read and pinned, before the table stands',
       'S385\'s second reading (the review\'s R9)', later=True)
# Here and not beside R009 to R011: an id comes from definition order, so a row
# defined above R126 would renumber every later row; and it must still come
# before tests/**, which would otherwise cover the file.
file_row(
    'tests/assets/perft_json/README.md',
    'written here (S412): names each perft fixture\'s source page with its URL, the '
    'date read and the terms it states, with what the TalkChess terms page says of '
    'posts, and which counts two recorded runs recounted (2026-08-14 with Stockfish, '
    'S205 with python-chess)',
    'S412',
    pin='sha256:ad8e13592071b5ed4f0dba92ebf8109c0b65fa5370fb18adb8125474262467ad',
    finding='F6', later=True)
rule('tests/**',
     'written here: the test framework and tests inherited from bitboard (CLAUDE.md) '
     'and this branch\'s',
     'CLAUDE.md; AGENTS.md TESTS',
     note='Stockfish and python-chess are named in comments as oracles (DEC-016, '
          'DEC-023); FENs are facts (S211\'s excludes)')
rule('tools/**', 'written here', 'DEC-015 (the agent builds the tooling), DEC-016')
rule('adocs/*.md', 'written here: the project\'s memory and studies',
     'AGENTS.md "Keep the memory current"; DEC-017')
rule('adocs/plan_done/S[0-9][0-9][0-9]_*.md', 'written here: finished steps',
     'AGENTS.md "The plan"')
rule('adocs/plan_current/S[0-9][0-9][0-9]_*.md', 'written here: steps in progress',
     'AGENTS.md "The plan"')
rule('adocs/plan_todo/S[0-9][0-9][0-9]_*.md', 'written here: agreed steps',
     'AGENTS.md "The plan"')
rule('adocs/audit/*.md', 'written here: audit and review reports',
     'AGENTS.md "Review and audit"')
rule('adocs/*/.gitkeep',
     'written here: empty files that keep the plan and audit directories (b6ef5c4, '
     'the moltke adoption)',
     'DEC-012 (the moltke plan adopted)')
file_row('adocs/data/README.md', 'written here: the index of the evidence directory',
         'AGENTS.md DATA; DEC-235',
         finding='F13')
file_row('adocs/data/DEC033_depth_vs_eval.tsv',
         'generated here by tools/depth_vs_eval.py', 'DEC-033; adocs/data/README.md')
file_row('adocs/data/ledger_seed.tsv',
         'written here: copied once from plan.md\'s ledger table at 0c3f0eb',
         'DEC-220; S233; adocs/data/README.md')
rule('adocs/data/comment_study/**',
     'written or generated here: the comment study, its scripts, counters, pilot and '
     'literature notes',
     'DEC-335, DEC-341; adocs/data/README.md')
rule('adocs/data/2026-09-04_test_review/*',
     'generated here: the evidence of adocs/audit/2026-09-04_test_review.md',
     'adocs/data/README.md')
rule('adocs/data/20[0-9][0-9]-[0-1][0-9]-[0-3][0-9]_*',
     'written here: dated studies and reviews, citing their sources',
     'adocs/data/README.md; DEC-145, DEC-221')
rule('adocs/data/S[0-9][0-9][0-9]**',
     'written or generated here by the step the name opens with: scripts, logs, '
     'readings, diffs, PGNs of games played here, fits',
     'that step\'s file (checked); AGENTS.md DATA; DEC-235',
     cond='step',
     finding='F13',
     note='PGNs hold games played here against other engines\' binaries (moves only, no '
          'FEN tags, except the three calibration PGNs, R116 to R118) and some readings '
          'hold Stockfish\'s analysis, both as evidence (DEC-016, DEC-023); none is a '
          'training input. The files here that hold CCRL list ratings have rows of their '
          'own (R025 to R035, R079 to R114, F3); so do S181_lynx_prs.tsv (R115) and the '
          'calibration PGNs. Readings that quote a single CCRL figure in prose are not '
          'rowed: S385\'s F3 names them')


# --------------------------------------------------------------------------------------

def glob_regex(pattern):
    out = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith('**', i):
            out.append('.*')
            i += 2
            continue
        if c == '*':
            out.append('[^/]*')
        elif c == '?':
            out.append('[^/]')
        elif c == '[':
            j = pattern.index(']', i + 1)
            out.append('[' + pattern[i + 1:j].replace('\\', '\\\\') + ']')
            i = j
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile('^' + ''.join(out) + '$')


def git(repo, *args, binary=False):
    env = dict(os.environ)
    env.setdefault('GIT_ALLOW_PROTOCOL', 'file')
    result = subprocess.run(['git', '-C', repo] + list(args), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        sys.stderr.write('S385: git %s failed: %s\n'
                         % (' '.join(args), result.stderr.decode(errors='replace').strip()))
        sys.exit(2)
    return result.stdout if binary else result.stdout.decode()


def tracked(repo, sha):
    entries = []
    for record in git(repo, 'ls-tree', '-r', '-z', '--full-tree', sha,
                      binary=True).split(b'\0'):
        if not record:
            continue
        meta, path = record.split(b'\t', 1)
        _mode, kind, obj = meta.decode().split(' ')
        entries.append((path.decode(), kind, obj))
    return entries


def step_ids(paths):
    ids = set()
    for path in paths:
        m = re.match(r'adocs/plan_(done|current|todo)/S(\d{3})_', path)
        if m:
            ids.add(m.group(2))
    return ids


def cond_holds(cond, path, steps):
    if cond is None:
        return True
    if cond == 'step':
        m = re.match(r'adocs/data/S(\d{3})', path)
        return bool(m) and m.group(1) in steps
    raise ValueError('unknown condition ' + cond)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--commit', default='HEAD')
    ap.add_argument('--repo', default=None,
                    help='the repository read (default: the one holding this script); '
                         'a checkout or a non-bare clone, since --out defaults into its work tree')
    ap.add_argument('--out', default=None,
                    help='the table written (default: adocs/data/S385_provenance.tsv in --repo)')
    ap.add_argument('--list', action='store_true',
                    help='also print every path with the row covering it')
    ap.add_argument('--since', default=None, metavar='COMMIT',
                    help='also list every path added or changed between COMMIT and '
                         '--commit with the row that covers it and whether the row is '
                         'pinned: what a re-run (S385 accept (6)) has to read')
    opts = ap.parse_args()

    repo = opts.repo or os.path.dirname(os.path.abspath(__file__))
    repo = git(repo, 'rev-parse', '--show-toplevel').strip()
    sha = git(repo, 'rev-parse', '--verify', opts.commit + '^{commit}').strip()
    when = git(repo, 'log', '-1', '--format=%cI', sha).strip()
    print('S385: commit %s (%s), repository %s' % (sha, when, repo))

    for r in ROWS:
        for column in COLUMNS:
            value = str(r.get(column, ''))
            if '\t' in value or '\n' in value:
                sys.stderr.write('S385: row %s column %s holds a tab or newline\n'
                                 % (r['id'], column))
                return 2
        r['regex'] = glob_regex(r['pattern'])

    ids = [r['id'] for r in ROWS]
    if len(set(ids)) != len(ids):
        sys.stderr.write('S385: a row id is used twice\n')
        return 2

    entries = tracked(repo, sha)
    steps = step_ids(path for path, _k, _o in entries)
    covered = {r['id']: [] for r in ROWS}
    unmatched = []
    refused = []
    pin_failures = []
    listing = []
    row_of = {}
    for path, kind, obj in entries:
        hit = None
        for r in ROWS:
            if r['regex'].match(path) and cond_holds(r['cond'], path, steps):
                hit = r
                break
        if hit is None:
            unmatched.append(path)
            continue
        row_of[path] = hit
        if hit['kind'] == 'refuse':
            refused.append('%s falls under %s %s' % (path, hit['id'], hit['pattern']))
            continue
        covered[hit['id']].append(path)
        listing.append((hit['id'], path))
        pin = hit['pin']
        if pin.startswith('sha256:'):
            if kind != 'blob':
                pin_failures.append('%s %s: pinned as a blob, is a %s' % (hit['id'], path, kind))
            else:
                got = hashlib.sha256(git(repo, 'cat-file', 'blob', obj, binary=True)).hexdigest()
                if got != pin[len('sha256:'):]:
                    pin_failures.append('%s %s: sha256 %s, pinned %s'
                                        % (hit['id'], path, got, pin[len('sha256:'):]))
        elif pin.startswith('gitlink:'):
            if kind != 'commit' or obj != pin[len('gitlink:'):]:
                pin_failures.append('%s %s: %s %s, pinned gitlink %s'
                                    % (hit['id'], path, kind, obj, pin[len('gitlink:'):]))
        elif pin != '-':
            pin_failures.append('%s: unknown pin form %s' % (hit['id'], pin))

    empty = [r['id'] + ' ' + r['pattern'] for r in ROWS
             if r['kind'] != 'refuse' and not covered[r['id']]]
    file_rows = sum(1 for r in ROWS if r['kind'] == 'file')
    refusing = sum(1 for r in ROWS if r['kind'] == 'refuse')
    shape = '%d file rows, %d rules, %d refusing' % (
        file_rows, len(ROWS) - file_rows - refusing, refusing)
    print('S385: %d tracked paths, %d rows (%s)' % (len(entries), len(ROWS), shape))

    if opts.list:
        for rid, path in listing:
            print('%s\t%s' % (rid, path))

    if opts.since:
        base = git(repo, 'rev-parse', '--verify', opts.since + '^{commit}').strip()
        changes = git(repo, 'diff', '--no-renames', '--name-status', '-z', base, sha)
        fields = [f for f in changes.split('\0') if f]
        count = 0
        for status, path in zip(fields[0::2], fields[1::2]):
            count += 1
            if status == 'D':
                print('S385: since %s: D %s (deleted)' % (base[:12], path))
                continue
            r = row_of.get(path)
            if r is None:
                print('S385: since %s: %s %s -> no row' % (base[:12], status, path))
            else:
                print('S385: since %s: %s %s -> %s %s, %s' % (
                    base[:12], status, path, r['id'], r['kind'],
                    'pinned' if r['pin'] != '-' else 'unpinned'))
        print('S385: since %s: %d paths added, changed or deleted' % (base[:12], count))

    for path in unmatched:
        print('S385: REFUSED, no row covers %s' % path)
    for what in refused:
        print('S385: REFUSED, a refusing row matched first: %s' % what)
    for what in empty:
        print('S385: REFUSED, row covers no path: %s' % what)
    for what in pin_failures:
        print('S385: REFUSED, pinned bytes moved: %s' % what)
    if unmatched or refused or empty or pin_failures:
        print('S385: REFUSED, %d unmatched, %d refused, %d empty rows, %d pins moved; '
              'nothing written'
              % (len(unmatched), len(refused), len(empty), len(pin_failures)))
        return 1

    out = opts.out or os.path.join(repo, 'adocs', 'data', 'S385_provenance.tsv')
    lines = [
        '# S385: every path commit %s tracks, traced to an origin. Written by '
        'adocs/data/S385_provenance.py; the reading and findings F1 to F18 are in '
        'S385\'s step file.' % sha[:12],
        '# commit %s, committed %s: %d paths, %d rows (%s); first match wins, in this '
        'order; ids are stable, rows added after the first reading numbered from R079; '
        '`--list` prints every path with its row.'
        % (sha, when, len(entries), len(ROWS), shape),
        '\t'.join(COLUMNS),
    ]
    for r in ROWS:
        values = dict(r, files=str(len(covered[r['id']])))
        if r['cond']:
            values['pattern'] = '%s (if: %s)' % (r['pattern'], r['cond'])
        lines.append('\t'.join(str(values[c]) for c in COLUMNS))
    with open(out, 'w', encoding='utf-8') as handle:
        handle.write('\n'.join(lines) + '\n')
    print('S385: every path covered, every row covering, every pin holding; wrote %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
