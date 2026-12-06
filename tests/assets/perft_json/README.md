# Perft fixtures: where the positions and counts come from

Each file here is a list of chess positions, written as FEN strings. For each
position it gives, depth by depth, the number of leaf nodes a perft search
reaches, and for some positions the same leaves broken down by kind (captures,
en passant, castles, promotions, checks and the rest). `tests/test_perft.cpp` and
`tests/test_movegen.cpp` read `perft.json` and `talkchess_perft.json` by name.
`tests/test_perft.cpp` names `debug_perft.json` only in a commented-out line, and
no test reads it.

S385's provenance audit (its finding F6) traced the files to the two pages below.
S412 read both pages again on 2026-12-06, at the URLs given, with the forum's
terms page, and compared the files with them, printed value against printed
value, without computing any perft count. Every statement about a page below is
from that reading. The FENs and the numbers are equal to the pages', with the
exceptions stated. The `enable` and `depth_limit` fields are this project's own:
neither page has them. The `comments` are described file by file below.

## `perft.json` and `debug_perft.json`: the Chess Programming Wiki

**The page.** "Perft Results" on the Chess Programming Wiki,
https://www.chessprogramming.org/Perft_Results, which redirected to
https://chessprogramming.org/Perft_Results. On 2026-12-06 the page carried this
banner: "This is a temporary, read-only recovery of the chessprogrammingwiki while
a longer-term plan is worked out."

**Its terms.** The page footer reads: "The chessprogrammingwiki is licensed CC
BY-SA 3.0 by its contributors." There, "CC BY-SA 3.0" links to
https://creativecommons.org/licenses/by-sa/3.0/. The footer's two other licence
statements are about the board images: the board software (chessground,
GPL-3.0-or-later) and the piece set ("cburnett" by Colin M.L. Burnett, CC BY-SA
3.0).

**Its credits.** The page lists "Contributors: GerdIsenberg, Alessandro Iavicoli,
Phhnguyen, Smatovic, Folkert van Heusden, Callum Moss." It credits Position 2 as
"also known as Kiwipete by Peter McKenzie". For Position 5 it cites "the results
given by Steven Edwards, July 18, 2015". It introduces Position 6 as "An
alternative Perft given by Steven Edwards". For the initial position it credits
Steven Edwards and Ankan Banerjee with the counts at depths 10 to 15, which no
file here holds.

**What `perft.json` holds.** Seven entries: the page's initial position and its
Positions 2 to 6, with Position 4 twice. The page gives Position 4 a second FEN,
introduced as "Or mirrored (with the same perft results)", and the file holds
both. Each FEN is the page's FEN line, except Position 2: the page's line ends in
`w KQkq -`, and the file adds `0 1`. The file's numbers were compared with the
page's tables cell by cell, for the same position, depth and column: all 315 are
equal to the page's cells. Where the page prints no column, the file holds
`null`: Position 4's discovery checks and double checks, and every column except
nodes for Positions 5 and 6 (144 cells in all). Under Position 2 the page adds
that the number of double checks at depth 5 "may be 2645 instead of 2637"; its
table and both files hold 2637. None of the file's seven `comments` (for example
"Tested at depth 7. Errors at depth 7") occurs on the page.

**What `debug_perft.json` holds.** One entry, Position 2 (Kiwipete). It is equal,
field for field, to the Kiwipete entry of `perft.json`.

## `talkchess_perft.json`: a post on the TalkChess forum

**The page.** https://talkchess.com/viewtopic.php?p=508921, page 2 of the thread
"A few positions to test movegen" (thread 47318, by the page's canonical link) in
the forum "Computer Chess Club: Programming and Technical Discussions".

**The post.** Post 508921, "Re: A few positions to test movegen", by the user
"mar". The profile box beside the post reads "Full name: Martin Sedlak". The post
is dated "Sun Feb 24, 2013 4:40 pm" in the page's time zone, UTC+01:00, and
2013-02-24T15:40:47+00:00 in the page's markup. It begins "Fixed version of all
positions (removed illegal first two):" and gives 28 lines of the form
`<FEN> perft <depth> = <count>`, two under each of 14 headings.

**Its terms.** The post states no licence and no terms of use. The page footer
links to pages named "Privacy", "Terms" and "Imprint". S412 read the "Terms"
page, https://talkchess.com/ucp.php?mode=terms, on 2026-12-06, and not the other
two. Titled "TalkChess.com - Terms of use", it says that by accessing the site
"you agree to be legally bound by the following terms". Of what users post, it
says that they agree not to post "abusive, obscene, vulgar, slanderous, hateful,
threatening, sexually-orientated or any other material that may violate any
laws"; that the site has "the right to remove, edit, move or close any topic at
any time"; and that "any information you have entered" is stored in a database
and "will not be disclosed to any third party without your consent". It says
nothing about copyright in posts or about copying or licensing them: the words
"copyright" and "copy" do not occur in its text, and the one licence it names,
the "GNU General Public License v2", is that of the forum software, phpBB.

**What the file holds.** 14 entries: the first line under each of the post's
headings, in the post's order. Each holds one node count: nine at depth 6, three
at depth 4, one at depth 5 and one at depth 7. Each entry's FEN, depth and node
count were compared with its line: 14 of 14 are equal. The file's other columns
are `null`. Its `comments` are not the post's headings as printed. Compared as
strings, seven are the words of their heading with the letter case changed and
the trailing colon dropped (for example "short castling gives check:" and "Short
Castling Gives Check"). The other seven are worded differently, and the tree does
not record where that wording comes from. The last entry is one of those seven:
the post's heading is "double check:", and the file's comment is "Stalemate &
Checkmate", the same as the comment on the entry before it.

## Which numbers this project recounted itself

Two recorded runs recounted some of these numbers with tools that are not this
engine. Every other number rests on its source alone. `test_perft` checks the
engine against the files; that tests the engine and is not counted here.

**2026-08-14, with Stockfish.** `adocs/audit/2026-08-14_test_review.md`, in its
list of what was run: "Every node count in `tests/assets/perft_json/perft.json`
and `talkchess_perft.json` re-derived with `stockfish dev-20260810-5062aee5` `go
perft`, depths 1 to 8: 56 of 56 identical." The files were the same bytes then as
now, at `15b1188`, the commit the record reviewed. The record does not list its
56 counts. The two files hold 63 node counts at depth 1 or deeper (49 in
`perft.json`, 14 in `talkchess_perft.json`) and two at depth 0. Exactly 56 of
the 63 lie between depth 1 and each entry's `depth_limit`, which is where
`test_perft` stops, and the item above it in the same record counts "56 layers"
for `test_perft`. That these are the 56 is S412's reading; the record does not
say it. The other seven are all in `perft.json`: the initial position at depths
8 and 9, Position 2 at depth 6, and Position 6 at depths 6 to 9. Two of them are
at depth 9, outside the record's "depths 1 to 8". The record names only
`perft.json` and `talkchess_perft.json`. It also compared the captures, en
passant, castles and promotions columns with the wiki's tables for the initial
position, Kiwipete and Position 3; that was a comparison with the source, not a
recount.

**2026-09-10, with python-chess (S205).** `adocs/plan_done/S205_perft_check_columns.md`
records that `adocs/data/S205_check_columns.py` with `--max-nodes 5000000`
"recounts 23 layers up to Kiwipete depth 4 with python-chess as an independent
board: every column agrees". By the script's rule, the 23 are the layers of
`perft.json` that `test_perft` compares (from depth 0 to `depth_limit`), that
fill at least one of the four check columns (checks, discovery checks, double
checks, checkmates), and that have at most 5,000,000 nodes: the initial position
at depths 0 to 5, Position 2 at 1 to 4, Position 3 at 1 to 5, and Position 4 and
its mirror at 1 to 4 each. The script compares the node count and the check
columns the file fills: all four in 15 of the layers, and only checks and
checkmates in the eight of Position 4 and its mirror. It walks the 22 layers at
depth 1 or deeper; at the initial position's depth 0 it sets the node count to 1
and the check columns to 0 without a walk. The step's text says the script
"compares all nine columns"; the script compares the ones named here, and this
note follows the script. The same record states the convention the four check
columns are written in. For Kiwipete at depth 5 it records that the 2645 leaf
paths the engine found to end with two checking pieces were replayed through
python-chess, and it states that 8 of them are mate; that layer was not
recounted whole.

**Not recounted by either run:** the seven node counts above `depth_limit`; the
two depth-0 layers; the captures, en passant, castles and promotions columns;
the check columns of every layer above 5,000,000 nodes; and `debug_perft.json`
as a file, although its numbers are the same as the Kiwipete entry of
`perft.json`.
