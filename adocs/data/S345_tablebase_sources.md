# S345 part (1): is there an independent description of the Syzygy format? -- 2026-12-06

S345's accept (1), S129's first act (DEC-258), documents only. Done 2026-12-06, about 04:40 to 05:05 CET, by
the S345 subagent. No chess judgement is made anywhere below; none was needed.

**Amended 2026-12-06, round two** (S345's fast check, findings 1 and 3): four candidates added and classed, two of
them read (R15, R16) and two declined (D12, D13); one rule for a prober's API documentation, applied to R13 and D6
alike; R11 reclassified by what its own text says; and the step route (A) would file, written at the end. **The
answer and the proposed route are unchanged.** R15 narrows two gaps of seven, the compression's storage and the block
structure, and closes none.

## The answer

**No.** No description of the three-to-five-man compressed format exists that is independent of a
generator's or prober's source and complete enough to write a prober from. What passes the
independence test (below) describes the design, and the compression's storage only in outline (R15), not
the file. What describes the file fails the test or was not read because it fails it.

**Proposed to the coordinator: "keep as a different step".** S129 as written stops here, as its own
2026-10-08 section says it must ("If none does, the step stops and is retired by a decision"). The
need it was kept for stands (DEC-365; DEC-381 (3)). Proposed in its place: an **own retrograde
generator** for three and four men, built into the engine, its tables the project's own data. That
route has no format question and no foreign file. The reasons and the options are at the end. The
decision is the owner's; S129 is carried to phase three whatever this reads (DEC-392 (2)).

## The test applied

A source counts as an independent description only if it passes T1 to T3. T4 is judged apart.

- **T1, origin.** The author learned the format by designing it, or from the files and an oracle, or
  from a text that passes T1 itself. A text whose author learned the format by reading or porting a
  generator's or prober's source fails.
- **T2, form.** The text is prose or mathematics, not a walk through the reference source: no code
  listing, and not written in the source's own identifiers or file names. A designer's text written in
  his source's field names fails T2. That is the strict reading of the brief's "walkthrough". T2 is
  about the text's form: prose, against the source's own identifiers used as its vocabulary. A prose post
  that names a single parameter in passing passes T2 and is recorded as "one identifier, not reproduced"
  (R15); D1 fails on eight, used as the description's vocabulary.
- **T3, licence.** The text may be read and a format implemented from it. Implementing a file format
  from a description copies no expression, so any published text passes for that use. Copying the text
  itself is not needed and not proposed. This is a reading, not legal advice.
- **T4, completeness.** Enough, alone, to write a prober that reads the real files bit-exactly.

**How a page was classed before its body was read.** By title, author and venue first. Then, where a
page could be code or derived from code, by a mechanical pass that printed only its shape: word count,
code blocks and how C-like their lines are, code identifiers in the prose, links, and the sentences
naming a provenance word (`source`, `code`, `port`, `generator`...). Forum pages were read through
WebFetch with an instruction to skip any post containing code and never reproduce code.

**Round two read a body only where it is the designer's own prose.** A forum thread was saved whole and a script
printed each post's author, date, words of prose, quotes, code blocks and how C-like their lines are, and the count
of code identifiers in the prose, and nothing else. A second script then printed only the designer's posts, with
code blocks replaced by a marker. Every designer post in both threads held no code block and no identifier of the
forms the scan detects: snake_case, camelCase, a call written `name()`, a file name. The scan cannot see a one-word
lowercase name, and reading R15 then met one (its row). Other
posters' text was not read except where the designer quotes it. The two scripts and their output went to the
coordinator with the step's hand-back; they print no content and are not in the tree.

**A prober's API documentation is not read** (one rule for R13 and D6). It is the prober author's description of
his code, generated with it (a Python module's from its docstrings, a CPAN module's from its POD), and it says
nothing of where its author learned the format, so it cannot pass T1. D6 was declined under this rule. R13 was read
in round one, before the rule was one; it is reclassified under it, and nothing below rests on it: what it gave,
probing semantics and DTZ's last bit, R1, R8 and R16 give from the designer.

## Sources read

| # | source | author, date | licence | origin (T1), form (T2) | what of the format it gives (T4) |
|---|---|---|---|---|---|
| R1 | "New 6-piece tablebases", talkchess `viewtopic.php?p=513581`, posts 1 and 8 to 10 | Ronald de Man (`syzygy`), 2013-04-02 and 04-05 | none stated (forum) | the designer; prose, no code | extensions `.rtbw` and `.rtbz`; WDL is five-valued (loss, loss drawn by the fifty-move rule, draw, win drawn by it, win: "WDL50+"); DTZ one-sided (the smaller side), draws and the win or loss sign not stored, DTZ50+ in moves where enough and plies where needed; custom compression, not LZMA, in blocks of 64 bytes; don't-care values (illegal positions, positions where a capture decides) set to whatever compresses best; captures resolved at probe time by probing the smaller tables, Chinook's idea |
| R2 | "Re: New 6-piece tablebase generator", CCRL board `kirill-kryukov.com/chess/discussion-board/viewtopic.php?f=6&t=6971&start=6` (CPW's footnote 25), posts 1, 4, 5, 9 | de Man, 2013-04-06 to 2014-02-26 | none stated (forum) | the designer; prose (post 8, by another user, contained code and was skipped) | WDL and DTZ generated together, grandfather method, two plies an iteration; tables permuted under several index orderings and the best chosen on test runs; DTZ values remapped by frequency within four ranges; the compression a variant of Re-Pair; ratio independent of block size but for bits at block edges; index tables included in the files; pawnful tables generated per pawn file; for four men of three types two like pieces kept together |
| R3 | "A different tablebase encoding format", talkchess `viewtopic.php?p=582725`, page 2 | de Man's posts 2, 4, 7, 2014-08-15 to 08-17 | none stated | the designer; prose | WDL in separate files from DTZ; sign removed from DTZ, draws don't-care; large-block schemes unsuited to probing |
| R4 | "The history of Syzygy tablebases", talkchess `viewtopic.php?p=753517`, page 1 | de Man's posts 3 and 5, 2018-03-06 | none stated | the designer; prose | the 2005 scheme was Re-Pair followed by Huffman coding; the rewrite stores less, reconstructing at probe time what it can |
| R5 | "Re: DTM50", talkchess `viewtopic.php?p=804007` (CPW footnote 30) | de Man, 2019-07-06 | none stated | the designer; prose | small blocks decompressed on the fly, no cache of decompressed data |
| R6 | "EGTB compression", talkchess `viewtopic.php?p=866151` | de Man's post 2, 2020-10-16 | none stated | the designer; prose | LZ4 or Zstandard only for the generator's intermediate files; the final files use a custom method |
| R7 | "New tablebase probing/interface code (and probing tool)", talkchess `viewtopic.php?t=85522`, page 1 | de Man and others, 2025-10 | none stated | posts with code blocks skipped | nothing on the format; links code repositories only |
| R8 | the generator's README, `raw.githubusercontent.com/syzygy1/tb/master/README.md` (README only, no source file) | de Man | its own "Terms of use": the generator's `src/` GPL-2.0-only; "Generated tablebase files may be freely redistributed" | the designer; prose | the two files per material and what each holds; WDL two-sided, DTZ single-sided; an embedded checksum (not MD5); `-p` stores DTZ ply-accurate, else DTZ may be off by one unless a table holds DTZ = 100; 3-5-man sizes 378 MB WDL, 561 MB DTZ. States no format and points to probing code |
| R9 | Chess Programming Wiki, *Syzygy Bases*, `chessprogramming.org/Syzygy_Bases` | the wiki's contributors; read-only recovery copy, no edit date | CC BY-SA 3.0 | compiled from R1, R2, R5 and de Man's 2020 reply, each cited; prose, no code | what R1 to R5 give, plus the checksum computed with code based on Google's CityHash; says nothing of headers, index layout or piece ordering |
| R10 | Wikipedia, *Endgame tablebase*, first 100000 characters | its contributors | CC BY-SA (not shown in the part read) | secondary; prose | the two tables, the five outcomes, the sizes; no compression method |
| R11 | Gomboc, Shelton, Miner, Ciardo, "Comparing Lossless Compression Methods for Chess Endgame Data", ECAI 2024, `rlair.cs.ucr.edu/papers/docs/ecai24.pdf`, its Syzygy passages | academics, 2024 | the PDF prints no licence | **fails T1, reclassified in round two**: its authors changed a prober's source, "We downloaded the Syzygy EGTs[4], and updated the code of Fathom[6] to return an appropriate result whenever an invalid, illegal, or already mated position is probed" (its 5.1), and "Fathom provides the capture search necessary to properly query the Syzygy EGTs" (5.3), so what it says of the format may come from that source. Round one called it a black-box user, wrongly. Prose | Syzygy "is a complex system"; it stores something other than the true value where a capture decides, so a probe needs a capture search; blocks; the five outcomes. No layout. Nothing below rests on it |
| R12 | Larsson and Moffat, "Offline Dictionary-Based Compression", Proc. IEEE 88(11), 2000, abstract page `people.eng.unimelb.edu.au/ammoffat/abstracts/lm00procieee.html` | academics | publisher's | independent of chess; prose | Re-Pair, the compression family R2 and R4 name: a dictionary inferred offline from the whole message and stored with it. Not this format's variant. The full text was not reached (its old host does not resolve) |
| R13 | `Chess::Plisco::Tablebase::Syzygy`, `metacpan.org/pod/...` (documentation only) | Guido Flohr, 2026-02-04 | "unrestricted" | **fails T1, reclassified in round two** under the rule for a prober's API documentation above, which declines D6; read in round one before that rule was one | probing semantics only (WDL, DTZ, cursed wins); DTZ's lowest bit dropped in places. No layout. Nothing below rests on it |
| R14 | Chess Programming Wiki, *Retrograde Analysis*, `chessprogramming.org/Retrograde_Analysis` | the wiki's contributors | CC BY-SA 3.0 | prose and one pseudocode loop header | read for the alternative below, not for the format: the algorithm, unmove generation, and the literature (Thompson 1986, Wu and Beal 2001-2002, and others) |
| R15 | "Re-Pair compression questions", talkchess `viewtopic.php?t=68236`, both pages, the designer's posts only (page 1 posts 2, 4, 6, 8, 10; page 2 post 1) | de Man (`syzygy`), 2018-08-17 to 2019-05-02 | none stated (forum) | the designer; prose, no code block, and no code identifier of the forms the shape scan detects, which cannot see a one-word lowercase name. **One identifier, not reproduced:** in passing, the designer names one parameter of his generator, a minimum pair frequency, as it is named in his code, with its value; neither the name nor the value is reproduced here. Passes T2 under the rule above. His probing method is told in prose, step by step, without a listing or the source's names; read as the designer's account of his method, not as a walkthrough | the compression's serialisation, in part: pairing stops at 4096 symbols or below a minimum pair frequency, a parameter of the generator; the pair tree is stored at 3 bytes a symbol, 12 bits for each child, 12 KiB at most; a symbol expands to at most 256 values and its length less one is stored in a byte, 4 KiB more; canonical Huffman coding over the symbols follows, stored as the number of symbols of each code length; a block holds at most 65536 positions, its count less one in 2 bytes; blocks of 64 bytes in his 2018 example, 32 in near-uniform tables; a probe finds the block, decodes symbols until it passes the position, then walks the pair tree by the stored lengths; don't-cares are filled during pairing, differently for WDL and DTZ; pawnful tables are compressed per pawn file. Not given: byte and bit order, where each part sits in the file, the order of symbols within a code length |
| R16 | "Syzygy endgame tables: Generation and first impressions", talkchess `viewtopic.php?t=49724`, three pages, the designer's posts only (page 1 posts 2, 4, 6, 8; page 2 posts 1, 4, 5, 7, 9; page 3 has none of his) | de Man, 2013-10-15 to 10-22 | none stated (forum) | the designer; prose, no code block and no code identifier | what R1 to R3 give, and: WDL stores both sides for speed, DTZ one side, with correct values for wins and losses and any value for draws, which WDL already settles; halving DTZ where the fifty-move rule draws anyway, considered for seven men; a round of captures before a value is stored: a winning capture makes it whatever compresses best, a drawing capture in a drawn position allows loss or draw; that choice made by local heuristics, not by the table's most frequent value; Huffman over "up to 4095 symbols that encode strings of win/draw/loss values". No layout |

## Found and classed without its body being read

| # | source | why not read |
|---|---|---|
| D1 | "Looking for a specification for Syzygy tablebases", talkchess `viewtopic.php?t=80823`, **posts 5 and 7** | By the designer (`syzygy`), 2022-10-15 and 10-16: 663 and 421 words of prose with three one-line code fragments and one six-line C block, the prose using eight code identifiers (seven snake_case names and a source file's name). **Fails T2** under the strict reading: a description of the file in the source's vocabulary. It is the only first-hand text found that reaches the file's layout. Its scope (WDL only, several parts left open) comes from a search engine's summary and was not verified. Posts 1 to 4 and 6 were read: a request for a specification; "Ronald de Man's implementation serves as the specification, if one exists"; a C# prober built from a Stack Exchange overview, Fathom and de Man's code; a planned specification abandoned as "not trivial" |
| D2 | Chess Stack Exchange, "How does Syzygy store its information?", answer 22210 (`chess.stackexchange.com/a/22210`) | By "Niklas", 2018-08-12, edited 2019-09-21, CC BY-SA 4.0. **Fails T1 by its own first sentence**: "Since there is no single comprehensive publication this is based on the probing code, the generator and various explanations from Ronald de Man". The mechanical pass printed that sentence and nine others naming a provenance word; the rest was not read. WebFetch refused the site and `curl` got 403; the metadata came from the public Stack Exchange API, anonymously |
| D3 | the generator's source, `github.com/syzygy1/tb` (and the forks `thebigfuzzy/tb`, `syzygy1/tb8gen`, the dump `uithub.com/syzygy1/tb`) | generator source, forbidden by the brief |
| D4 | probers: `syzygy1/probetool`, `syzygy1/Cfish` `src/tbprobe.c`, `jdart1/Fathom`, Stockfish `src/syzygy/tbprobe.cpp` (copies on huggingface.co, grok.dragonflybsd.org, cdn.jsdelivr.net, isip.piconepress.com) | prober source, forbidden |
| D5 | `shakmaty-syzygy` on docs.rs (`src/.../types.rs`, its README) | a port of the prober; source |
| D6 | python-chess's `syzygy` documentation page on readthedocs | a prober's API documentation, generated from its docstrings: declined under the rule above, which R13 now falls under too |
| D7 | DeepWiki, "Syzygy Tablebases" (`deepwiki.com/official-stockfish/Stockfish/7.3-syzygy-tablebases`) | a generated walkthrough of Stockfish's source, by its own description in the search result |
| D8 | the Lichess blog post "7 piece syzygy tablebases are complete" | 403 to WebFetch; not retried |
| D9 | ChessBase and Fritz help pages (Fritz 15, 16, 18, 19; CBase 16, 17), the ChessBase news article, HIARCS forum, kirill-kryukov.com's download page, chessmate.cloud, `ekbann/endgameturbo4` | user help, journalism, downloads or a probing service, by title; not format descriptions |
| D10 | Gomboc and Shelton's earlier papers (IWLS 2020, ACG 2021, the two `par.nsf.gov` copies) | the same line of work; R11, the latest, was read as its representative, describes no layout, and fails T1 on its own text |
| D11 | Kristensen, master's thesis, Aarhus 2005 (CPW footnote 28); Haworth, "Chess Endgame News", ICGA Journal 37(2), 2014 | academic background on index permutation and on metrics; not descriptions of this format |
| D12 | Haworth, "Chess endgame news: 7-man 'Syzygy' DTZ50'' EGTs", ICGA Journal 40, pp. 372-373, accepted 2018-12-20, published 2019-03-25 (`centaur.reading.ac.uk/80273`, the repository's record: metadata and abstract only) | Two pages of news by an academic, not the designer. The abstract: the seven-man tables' production by Bojun Guo and de Man, "evolving the latter's code". Nothing of the format in it; classed as D11's Haworth 2014 is |
| D13 | revoof, "Optimizing the tablebase server", lichess.org blog, 2024-07-06 (`lichess.org/@/revoof/blog/optimizing-the-tablebase-server/MetV0ZQd`) | **Fails T1**, by its author: a probing service's operator, not the format's designer, so whatever it says of the file was not learned by designing it. Classed from the title, author, date and the search tool's summary (query 10), and not fetched. The summary this session received is on storage and I/O (integrity checks, `pread` against memory maps, splitting requests); another summary is reported to name the file's block-length list and its sparse index, which T1 decides the same way |

## What the independent sources give, and what a prober needs that none gives

Given, by R1 to R9 together: two files per material and what each holds; the five-valued WDL50+ and
the one-sided DTZ50+ with its moves-or-plies rule; small compressed blocks (64 bytes in 2013); a
Re-Pair variant, Huffman coding in the 2005 form; don't-care values and capture resolution at probe
time; per-table index orderings chosen at generation; pawnful tables per pawn file; an embedded
checksum. R16 confirms these from 2013 and adds how the don't-care values are chosen. R15 adds, for the
compression: the pair tree's entry (3 bytes, two 12-bit children, at most 4096 symbols), each symbol's
length less one in a byte (at most 256 values), canonical Huffman stored as a count of symbols per code
length, and a block's position count less one in 2 bytes (at most 65536).

**Does R15 move the answer to accept (1)? No.** It narrows the third and fourth bullets below and closes none:
the header, the index function, the block-length table and its sparse index, the DTZ map, the exact
capture rule and the checksum's input stay ungiven, and within those two bullets so do the byte and bit
order, the placement of each part, the symbol order within a code length, and how each table records its block
size and where each block starts.

Not given by any source that passes T1 and T2, and each needed to read a real file:

- the header: magic bytes, flags, how the chosen piece order and index ordering are written;
- the index function: the king-pair and symmetry reduction, how like men are combined, the pawn-file
  split, and how the stored ordering maps a position to an index;
- the compression's serialisation beyond R15's outline: the byte and bit order of the tree entries,
  the length bytes and the codes; where each sits in the file; the order of symbols within a code length,
  the code-length range and the width of its counts; how the leaf values map to WDL or DTZ values;
- the block structure beyond R15's per-block count: how each table records its block size, the block-length
  table, any sparse index into it;
- the DTZ value map and the four ranges, and the flags R8's `-p` sets;
- the exact capture and en passant resolution rule a probe must apply, which decides what a stored
  value means (R1 and R16 give its outline only);
- the checksum's exact input.

## Exposure log

The search tool returns its own summary of the results, and three of those summaries quoted content
from pages this pass then declined; in round two, one page that was read named a source identifier.
Recorded so that whoever implements S129's successor knows what this session saw. **None of the quoted
content is used above, and none of it, nor the identifier's name or value, is written into the tree.**

- A summary quoted one line and one structure name from a copy of Stockfish's `tbprobe.cpp` (query 5).
- A summary quoted the WDL file's magic bytes from shakmaty-syzygy's source page (query 1).
- Two summaries paraphrased a header field from D1's posts (queries 6 and 8).
- Round two: R15's designer post names one parameter of his generator as it is named in his code, with its
  value. Read, since the shape scan could not see it; neither the name nor the value is written into the tree.

Code hosts were blocked in the searches after query 5; summaries still paraphrased D1. A from-scratch
implementer should expect the same. Round two's one search (query 10) summarised D13, the declined blog
post, at length; the summary this session received named nothing of the format.

## Requests made

Nothing identifying the project, its repository, its owner or any path was in any request. Fetches
were anonymous: WebFetch, or `curl` with a generic user agent. Nothing downloaded was executed; the
one PDF was read with `pdftotext`. The downloaded pages sit in the session's scratch directory and are
deleted at the step's close.

Searches, verbatim:

1. `Syzygy tablebase file format specification`
2. `Syzygy rtbw rtbz file format description compression`
3. `Ronald de Man tablebase compression scheme explained forum`
4. `chess stackexchange how do Syzygy tablebases work internally format`
5. `Syzygy tablebase indexing pieces encoding description pairs Huffman block`
6. `unofficial documentation of the Syzygy endgame tablebase format written description` (code hosts
   blocked)
7. `endgame tablebase compression paper Syzygy comparison Gomboc Shelton`
8. `"Syzygy" tablebase format reverse engineered OR "clean room" prober independent implementation
   description` (code hosts blocked)
9. `Larsson Moffat "Offline dictionary-based compression" Re-Pair 1999 Proceedings of the IEEE`
10. `"Optimizing the tablebase server" lichess blog` (round two; code hosts blocked)

Pages fetched: R1 to R14 and D1 (the thread page, shape only for posts 5 and 7), D2 through
`api.stackexchange.com` (`answers/22210`, `questions/22207`, `users/3122`, the body for the
mechanical pass only), D8 (403), and `www.larsson.dogma.net/dcc99.pdf` (host does not resolve).
Round two, anonymous `curl` with a generic user agent: talkchess `t=68236` (two pages), `t=49724` (three
pages), the repository record `centaur.reading.ac.uk/80273/`, and R11's PDF again, for the two sentences
quoted in its row.

## For S129's successor: the options, and the one proposed

**(A), proposed: an own retrograde generator, three and four men, inside the engine.** The tables
are computed by the engine's own code from the rules, so they are the project's own data and raise no
copying question (DEC-016). No file has to be supplied, so they also play where nobody supplies one,
the gap DEC-365 names. Retrograde analysis has an independent literature, read at R14's level: Thompson
1986, Wu and Beal 2001-2002. Of the three endings DEC-381 (3) leaves to S129, bishop and knight
against king and queen against rook have four men, rook and pawn against rook five; the rook and two
bishops against a bare king that DEC-381's context also lists have three and four. Sizes, from `S345_table_sizes.py` (arithmetic, not a measurement):
462 king pairs under the board's eight symmetries, 1806 under the mirror; all 35 three- and four-man
tables hold 160 million positions both sides, 38 MiB at 2 bits and 152 MiB at a byte; bishop and
knight against king 3.5 million, queen against rook 3.5 million; rook and pawn against rook 635
million, 605 MiB at a byte; all 110 five-man tables 33 billion, 7.8 GiB at 2 bits. So three and four
men fit in memory, generated at start-up or for one table on demand when the root reaches it. Five
men do not fit, and would be a file format of the project's own. Unmeasured: generation time;
whether the rating list admits tables an engine computes itself (its conditions as DEC-085 and
DEC-089 record them do not say); and which metric converts within the fifty-move rule. A win-draw-loss table steers the
search, but conversion needs a distance. DTZ50 is R1's definition, and DTM is the simpler one.

**(B) Keep the Syzygy route under an owner ruling that admits D1** (T2 waived for the format's own
designer), and recover what D1 leaves open by black-box work on the freely redistributable files (R8),
with another engine's binary as the oracle (DEC-016 allows it). Cost unknown and large; D1's scope is
unverified, and D1 is WDL only by a search summary's account. It needs the rating list's own files to
play.

**(C) Fathom** (MIT), an exception to the COPYING rule and a dependency. Already refused (S129's 2026-10-08
section; DEC-258 (9)), listed for completeness.

**(D) Retire outright.** The conversion rates stay a stated limitation (S390), and nothing answers
DEC-381 (3)'s endings. The hand-written bishop-and-knight term carried with S129 is then the only
remedy on the record; under (A) a four-man table subsumes it.

## Proposed step, pending the owner's route

Not filed in `adocs/plan_todo/`. It exists only if the owner rules route (A) on S129's route, the first question
S345 puts (S129's own file, its 2026-12-06 section). It is then filed with the next free id and carried to phase
three with S129 (DEC-392 (2)).

- **goal:** three- and four-man endgame tables computed by the engine's own retrograde generator and probed in the
  search and at the root, in place of a Syzygy prober (S129's successor on route (A))
- **accepts:**
  1. the generator is written from the published descriptions of retrograde analysis (named in the step, DEC-221's
     form) and from no tablebase generator's or prober's source;
  2. every three- and four-man material table is generated, and its win-draw-loss and its distance metric (DTZ50 or
     DTM; the step states which and why) are checked against a Stockfish binary with tablebases as the oracle, on a
     fixed random sample of positions per table, with zero disagreements;
  3. memory and generation time are measured and stated (start-up, on demand, or both; the step says which);
  4. win-draw-loss is probed in the search under a piece-count bound and the distance at the root, with a direct
     guard test and a mutant it kills (DEC-141's tier);
  5. the rating list's view of engine-computed tables is recorded before the SPRT;
  6. the SPRT runs with adjudication off, after DEC-143's 1000-game A/A for that harness change;
  7. a zero is recorded as zero.
- **excludes:** the five-man tables and any file format of the project's own; the Syzygy format; the hand-written
  bishop-and-knight term carried with S129, which this step would subsume and which is retired only by its own
  decision.
