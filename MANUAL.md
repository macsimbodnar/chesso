# Chesso — user manual

For running the engine. To build or change it, see `DEV_MANUAL.md`.

Chesso is a UCI engine. It has no graphical interface of its own: point a UCI
GUI at the binary, or type the protocol at it directly.

## Install

Build it (see `DEV_MANUAL.md`) and use `build/src/chesso`. There is no installer
and no packaged release.

`build/src/chesso` is built `-march=native`. That is right for a binary you built
on the machine you play on and wrong for one you copy anywhere else: it uses
whatever instructions the building machine has, and on an older machine it stops
with an illegal instruction rather than running slowly. **To move a binary to
another machine, build one that targets an instruction set instead of a machine:**

```
./build_release.sh bmi2        # Intel Haswell (2013) onward, AMD Zen3 (2020) onward
./build_release.sh avx2        # AMD Zen1 and Zen2
./build_release.sh portable    # anything from about 2010 onward
```

Output is `build-release-<arch>/src/chesso`, profile-guided and the same engine —
node for node the same search, so the three differ only in speed. `bmi2` is what
gets played on a rating list. If you do not know which one, `portable` runs
everywhere the other two do.

In a GUI, add a new engine and give it the path to that binary. In a shell:

```
$ ./build/src/chesso
uci
id name Chesso 47be85b native
id author MazerFaker
option name OwnBook type check default false
option name Book File type string default <embedded>
option name Best Book Move type check default false
option name Hash type spin default 16 min 1 max 4096
option name Threads type spin default 1 min 1 max 1
uciok
```

**`id name` says which build this is**, not just which engine:

```
id name Chesso <sha>[-dirty] <arch>[ tune]
```

- `<sha>` is the short commit the binary was compiled from, stamped at build
  time — a rebuild after a commit picks up the new one with no reconfigure. It
  is `unknown` when the binary was built outside a git checkout.
- `-dirty` is appended when tracked files were modified at build time
  (`git diff --quiet HEAD`). Untracked files do not set it; `fastchess.sh`
  counts them as a change to the candidate, since the build globs `*.cpp`.
- `<arch>` is the instruction set the binary targets: `bmi2`, `avx2`,
  `portable` or `native` — the four `CHESSO_ARCH` takes. `build_release.sh`
  takes the first three and refuses `native`, which is `build/`'s default.
- ` tune` is appended only by the tuning build, which exposes every search
  parameter as a UCI option and is never the binary a result is taken from.

A GUI shows the whole string in its engine list, which is the point: two
entries called `Chesso` are two files, and this says which commit each one is.
`fastchess.sh` refuses to start a match when a side answers a sha other than
the one it labelled that side with.

## Options

| name | type | default | range | effect |
|---|---|---|---|---|
| `OwnBook` | check | `false` | — | play from the engine's own opening book when the position is in it. Only `true` and `false` are recognised; any other value leaves the setting unchanged. Was `Use Book` until S172 |
| `Book File` | string | `<embedded>` | — | which book. `<embedded>` and an empty value both mean the book compiled into the binary — see "The book it ships with" below; anything else is a path to a Polyglot `.bin`, loaded when the option is set. A file that does not open, is not a whole number of 16-byte entries, or whose keys are not sorted is **refused**, and the engine then plays with no book at all rather than falling back to the built-in one — the refusal and its reason are printed as `info string book [<path>] not loaded: <why>. Playing without a book`. The value runs to the end of the line, so a path with spaces in it needs no quoting; each run of white space in it, a tab included, reads as one space (see "Commands") |
| `Best Book Move` | check | `false` | — | `false` draws among the position's book moves in proportion to their Polyglot weight; `true` always plays the heaviest entry. Before S172 the draw was uniform and the weight was never read |
| `Hash` | spin | 16 | 1 to 4096 | transposition table size in MB, clamped into range. Every megabyte is used, as 16384 cache-line clusters of three entries each (S119; until then the entry count was rounded down to a power of two). When the machine cannot allocate it in full the table is halved in whole megabytes until it can, or dropped when even 1 MB fails, and the engine says so in one `info string` line — see below and known bugs. A value that is not an integer in full is **refused** on the UCI channel in every build, and the table keeps the size it had — `0x40`, `64abc` and `12.5` are refused rather than read as 0, 64 and 12, which is what they bought until S209 |
| `Threads` | spin | 1 | 1 to 1 | present so GUIs that insist on setting it do not fail. **The search is single-threaded**; any value other than `1` is ignored with a warning in the log |

**An option name is not case sensitive, and neither is a check option's value.**
`setoption name hash value 64`, `HASH`, `ownbook` and `Best BOOK Move` are the
options above, and `True`, `TRUE` and `true` are all `true` — the protocol's own
rule (`UCI.txt`: the name and value "should not be case sensitive"), which this
engine did not follow until S209. The **value** of `Book File` is not folded,
because it is a path and a filesystem may care; neither is a spin value, which
is a number.

Set them the usual way:

```
setoption name Hash value 256
setoption name OwnBook value true
setoption name Book File value /Users/me/My Books/perfect.bin
```

Those five are the whole option surface of the engine you get from
`cmake --build build`. There is a second, separate build with more of them.

**"A warning in the log", here and below, means a debug build.** Every warning
this file mentions is written through the `LOG_*` macros, which compile to
`if (false)` under `NDEBUG` (`src/log.hpp`), and the distributed binary is a
release build. There is no log file either. So in the binary you actually run
those cases are silent; build without `NDEBUG` and they go to stderr. **These
three options are log-only in every build, including the tune build** — the code
that handles them is the release build's, and S137 did not touch it. The tune
build's own options, below, are the exception and answer over UCI.

**A whole `Hash` value the machine cannot allocate in full is reported**, in both
builds. The engine halves the size in whole megabytes until an allocation
succeeds and plays with that table; when even 1 MB fails it plays without one.
Either way the `setoption` prints one line, in one of two shapes:

```
info string refused [Hash] <value>, <asked> MB could not be allocated. Using <granted> MB
info string refused [Hash] <value>, <asked> MB could not be allocated. Playing without a transposition table
```

`<value>` is the token as sent and `<asked>` is that value clamped into 1–4096,
so `value 100000` on a machine that can map 256 MB but not 512 MB prints `info
string refused [Hash] 100000, 4096 MB could not be allocated. Using 256 MB`. The
line is printed before the `setoption` returns, so an `isready` sent after it is
answered after it; a search running when the `setoption` arrives is stopped
first, so its `bestmove` comes before the line. A size allocated in full prints
nothing. `ucinewgame`, `clean-tt` and `bench` clear the table in place and
allocate nothing. Two shortfalls are not reported — the table allocated at
start-up and Linux's overcommit — see known bugs.

### The book it ships with

172232 Polyglot entries over 129613 positions, 2755712 bytes, sha256
`77f47f1bd184df6d1e6be539c354b526558d2e4970c6dc565c5ea53e5db06b58`. Lines run to
16 plies and no further, so the engine leaves the book by move 9 at the latest.

It is built by this project, from `books/8moves_v3.pgn` — 34700 balanced
eight-move openings, published under CC0-1.0 and committed here with its
digests — read through the engine's own move parser and keyed with the engine's
own Zobrist. `build/tools/make_book` is the tool and `DEV_MANUAL.md` has the two
commands that reproduce the file byte for byte. An entry's weight is the number
of those 34700 lines that played the move, which is what `Best Book Move` and
the weighted draw select on.

**The weighted draw can be pinned from outside the engine.** `CHESSO_BOOK_SEED`
in the environment is read **once, at startup**, after the book is loaded and
before any command: a **non-empty whole base-10 unsigned number**, consumed to
its last character, seeds the generator the draw reads, so two processes started
with the same seed and given the same position play the same book move. Nothing
else in the engine reads the variable. `Best Book Move true` never consults the
generator at all, so the seed cannot move what it plays.

Anything else — letters, a sign, a decimal point, trailing text, leading space,
an empty value, a number no 64-bit unsigned integer holds — is **refused** at
startup, on the UCI channel and in **both** builds, in this shape:

```
info string refused [CHESSO_BOOK_SEED] <value>, not an unsigned 64-bit decimal integer. Seeding the book draw from std::random_device
```

and the seeding then falls back to `std::random_device`, which is also what an
unset variable leaves in place. So a GUI or a match harness that sets nothing
gets a different opening line every process, as it should; the variable exists
so the book path can be driven by a test, and no match this project records sets
it.

Nothing in it comes from another engine. Before 2026-09-03 the shipped book was
a 163141-entry file inherited from the `bitboard` branch that nobody could
account for; it was deleted rather than shipped unattributed.

### The tune build, which is not the release binary

A build configured `-DCHESSO_TUNE=ON` exposes every search parameter as a spin
option so an external tuner can set it without recompiling. **It is a
measurement harness and not the engine you should play with.** In the release
binary each of these is a constant the compiler folds into the instruction that
uses it; in the tune build it is a variable the search has to load, and that
costs time no fixed-depth node count can show you. Every strength measurement
this project records is taken on the release build.

Build it beside the normal one and it will not disturb it:

```
cmake -S . -B build-tune -DCMAKE_BUILD_TYPE=Release -DCHESSO_TUNE=ON
cmake --build build-tune -j12
```

Set a parameter exactly like any other option, before or between searches:

```
setoption name RfpMargin value 120
setoption name LmrDivisor value 210
```

A name that is in the table, with a value outside the range below, is **refused
and left unchanged** — not clamped. Sent with no `setoption` at all, the tune
build searches exactly what the release build searches.

**A parameter that cannot be set is answered on stdout, since S137**, and so is
an option this build does not have at all. One `info string` line, in one of
three shapes:

```
info string refused [<name>] value <value>, outside [<min>, <max>]
info string refused [<name>] value <value>, not an integer, range [<min>, <max>]
info string refused [<name>], unknown option
```

The whole value has to be an integer: `0x50`, `120.9` and `12x` are refused, not
read up to the first character that does not fit. A number too large for the
range, and one too large for any `int`, both get the first line.

The **name** is matched without regard to case, like every other option name, so
`rfpmargin` sets `RfpMargin` and the third line is for a name that is not a
parameter in any casing. Until S209 a mis-cased name was answered `unknown
option`, which a tuner had no way to tell from a misspelling.

Two things are outside this. `OwnBook`, `Book File`, `Best Book Move`, `Hash`
and `Threads` are handled by code the release build shares, so a bad *value* for
one of them is log-only as described above — only an unrecognised *name* is
answered. Two exceptions within the exception, both because silence there reads
as success: a book `Book File` cannot load, and a `Hash` value that is not an
integer in full, are reported on the UCI channel in **both** builds, in these
two shapes:

```
info string refused [Hash] <value>, not an integer
info string refused [Hash] <value>, out of range
```

The first is for a token `Hash` cannot read in full (`0x40`, `64abc`, `12.5`,
`+64`, an empty value); the second for a well-formed integer no `long long` can
hold. A whole integer outside 1–4096 is neither: it is still clamped, so
`value -5` buys the minimum and prints nothing. And the release build
prints nothing in any of the three cases above: the parameters are not options
there, and the three parameter lines are `CHESSO_TUNE` only.

A legal value prints nothing, and there is still **no readback** — `uci`
re-prints each parameter's compiled default, not its live value — so the absence
of a refusal is the only confirmation the value was taken.

| name | default | range | effect |
|---|---|---|---|
| `QuietHistoryMax` | 8831 | 1 to 32767 | the gravity bound on a quiet history entry. Every score the table holds lies in `[-QuietHistoryMax, +QuietHistoryMax]`, which is the whole quiet ordering band, both edges. Both bounds are arithmetic: the update divides by this value, and the entry is an `int16_t`. Replaced `OrderHistoryMax` at S093, whose 600000 was a saturation ceiling on an unbounded accumulator. Fitted by this project's own SPSA lane at S222 from the 8192 it shipped as |
| `HistoryBonusQuad` | 6 | 0 to 1024 | the `depth * depth` coefficient of the bonus a quiet move that caused a cutoff is credited with |
| `HistoryBonusLin` | 19 | 0 to 4096 | the `depth` coefficient of the same bonus |
| `HistoryBonusConst` | 2 | -32768 to 32767 | the constant term of the same bonus. Negative is legal: the published linear form is `300 * depth - 250` |
| `HistoryMalusQuad` | 0 | 0 to 1024 | the `depth * depth` coefficient of the malus every quiet tried before the cutoff move at that node is charged |
| `HistoryMalusLin` | 17 | 0 to 4096 | the `depth` coefficient of the same malus |
| `HistoryMalusConst` | 36 | -32768 to 32767 | the constant term of the same malus. All six coefficients are this project's own SPSA fit at S222, the first that ever moved them off the `depth * depth` seed they shipped as; the fit does split the two halves, leaving the bonus quadratic and the malus linear |
| `ContHistBonus` | 17 | 0 to 1000 | one-ply continuation history: the bonus its cutoff cell is credited with, in **thousandths of that table's own band at remaining depth 11**, graded quadratically in the remaining depth like plain history's. 0 switches the table off — nothing is written and the ordering term is identically 0 — and 1000 is one whole band in a single update at that depth, past which the clamp makes every larger value the same engine. This and the two rows below are this project's own SPSA fit at S222, from seeds of 15, 15 and 25 |
| `ContHistMalus` | 18 | 0 to 1000 | the same unit, for the malus every quiet tried before the cutoff move at that node is charged in the continuation table |
| `ContHistWeight` | 26 | 0 to 2000 | how much of the quiet ordering band the continuation term may span, as a percentage of its raw entry: `score_move` returns `quiet_history + ContHistWeight * cont_hist / 100`. At the fitted setting the term spans 8519 against plain history's fitted 8831, so the two carry very nearly equal authority — the seed put them at 8191 against 8192 and this project's own SPSA lane at S222 barely moved either. The continuation table's own bound is fixed at 32767, the `int16_t` ceiling, and is not an option: a bound and a weight over one table are one degree of freedom, not two. 2000 is where the widened quiet band would stop clearing the countermove band by 100 |
| `MaxQsearchDepth` | 19 | 1 to 64 | how many plies quiescence may keep going on its own before it stops and returns its stand-pat score |
| `QsFutility` | 1 | 0 to 1 | per-move futility in quiescence (S112). At **1**, out of check, a capture whose best case -- the stand pat plus `QsFutilityMargin` plus the value of what it takes (an en passant capture takes a pawn) -- is still at or below alpha is skipped before the exchange evaluation is asked, and that best case is folded into the node's returned value rather than dropped. Never while in check, never on a promotion, never on a capture that gives check. At **0** the test is not made at all and the engine is the one before S112, bench signature included. A verdict switch, not a setting to sweep |
| `QsFutilityMargin` | 226 | 0 to 2000 | the margin in that test, in the evaluation's own units (a pawn was 94 at the seed's weights, 84 since S083's refit, 99 since S126's). Seeded at two pawns from the wiki's Delta Pruning page ("typically around 200 centipawns"), 188, and fitted by S261's lane to 226. The floor of 0 is what keeps a skip from ever lifting the node above the alpha it was entered with. 0 does **not** switch the rule off -- it still skips a capture whose victim alone cannot reach alpha; `QsFutility` 0 does |
| `QsQueenPromotions` | 1 | 0 to 1 | whether quiescence searches a promotion to a queen that takes nothing (S131). At **1**, out of check, it searches every capture and every such queen promotion; the three underpromotions that take nothing are never searched there, and a promotion that takes something is searched as the capture it is either way. The promotion meets the same two tests a capture does -- `QsFutility` exempts every promotion, and the exchange evaluation declines one whose exchange loses material; a promotion that takes nothing reaches that evaluation because nothing is taken, while one that takes something is a pawn's capture and is let through before it is asked -- and is searched after every capture of a piece worth at least its taker and before every other capture. In check every legal move is searched whatever this is. At **0** a promotion that takes nothing is not searched, and the engine is the one before S131, bench signature included. A verdict switch, not a setting to sweep |
| `RfpMargin` | 63 | 0 to 2000 | reverse futility pruning: centipawns per remaining ply the opponent is assumed able to claw back |
| `RfpMaxDepth` | 15 | 0 to 63 | the largest *remaining* depth reverse futility pruning is applied at — a distance to the leaves, not from the root. At 15 that is every depth this engine reaches, so it confines nothing in practice; every value from 10 up behaves identically. 0 switches the rule off. Lowering it finds deep mates and costs rating: 4 is the largest value at which the constructed set reports any mate in five, and it lost an SPRT at −7.31 nElo over 14808 games (S148, DEC-158) |
| `RfpMinPly` | 3 | 3 to 63 | the shallowest ply reverse futility pruning, and since S116 razoring, is applied at. The top of the tree is searched properly. The range's floor is 3 since S251 because the mate-safety suite goes red below it through razoring, not for an arithmetic reason; under reverse futility alone it went red only below 2, the floor S142 set (S145, DEC-095), and the tune build now refuses 2 (`info string refused [RfpMinPly] value 2, outside [3, 63]`) and keeps its default. Since S156 the mined breadth set says the same from the other side: with S101's threat family, 158 of its 318 mates are found at the exact distance at 3, 159 at 2 and 154 at 1 and 0, against a floor of 157, the owner's, and the gate built at 1 red at 154 with it (S156's script, 2026-11-01, `adocs/data/S101_goldens.txt`, `adocs/data/S101_mined_floor_157.log`, DEC-343); with S125's pawn structure family before it, 168 at 3, 162 at 2 and 158 at 1 and 0 against a floor of 159 (2026-10-31, `adocs/data/S125_goldens.txt`); with S123's passed pawn family before it, 160 at 3, 158 at 2 and 153 at 1 and 0 (2026-10-30, `adocs/data/S123_goldens.txt`); with S121's mobility table before it, 165 at 3, 165 at 2 and 154 at 1 and 0 (2026-10-29, `adocs/data/S121_goldens.txt`); with S296's rule before it, 160, 161 and 159 against 159 (`adocs/data/S296_goldens.txt`); with S135's piece placement weights, 160 of its 318 mates are found at the exact distance at 3, 156 at 2 and 156 at 1 and 0, against a floor of 158 (S156's script, 2026-10-26, `adocs/data/S135_goldens.txt`); with S083's evaluation before them, 159, 158 and 154 (2026-10-23, `adocs/data/S083s_mined_floor.log`; the floor lowered from 163 by the owner, DEC-313 (1), and the gate built at 1 red at 154 with it, 2026-10-25; S293's tree, reverse futility's table guard on the weights before S083, read 163, 166 and 160 against 163; S286's tree, S099's pawn correction relanded, read 164, 165 and 160 on 2026-10-15, and S099 the same on its own landing; S261's vector read 160, 163 and 156 against 159, and S250's tree 146, 146 and 143 against 145). Since S116 razoring reads the same floor (DEC-248), and at **2** it reaches the ply-2 node of a mate in two: the tune build there finds 17 of the 26 S145 mates in two at the first iteration that can hold them, so the suite goes red at 2 through razoring and 3 is the minimum |
| `RfpTtEstimate` | 1 | 0 to 1 | which number the reverse-futility margin is subtracted from. At **1**, the value since S234, it is the node's *estimate*: the table's own score for this position where the entry's bound certifies the direction that score has moved in from the static evaluation — a lower bound above it may raise the number, an upper bound below it may lower it, and nothing else is taken, never a score inside the mate band and never at a node in check. The bound the rule returns is that same number less the margin. At **0** both read the static evaluation -- since S099 the corrected one, so the engine is the one before S234 only with `CorrHistMax` 0 as well. The estimate is never stored or compared across plies at either setting: the table's evaluation field holds the raw static evaluation, and the improving flag compares the static evaluation with S099's pawn correction added. The "static evaluation" here and in the rows below is that corrected one since S099. The same estimate has fed the futility margin in the move loop since S109 and is not switched there |
| `RazorMargin` | 242 | 0 to 2000 | razoring's margin (S116). At a node off the principal variation, not in check, not inside S097's verification search, at most `RazorDepth` plies from the leaves and at least `RfpMinPly` from the root, with alpha outside the mate band, a static evaluation this far or more below alpha sends the node to quiescence on its own window, and quiescence's score ends the node only if it is itself at or below alpha; above alpha the node is searched as before. The static evaluation and never the table-tightened estimate, with S099's pawn correction added since S099. Three pawns in the engine's own scale, the wiki's "~three pawns", 282, the seed S261's lane fitted to 242. No value of it is off |
| `RazorDepth` | 1 | 0 to 8 | the deepest remaining depth razoring runs at (S116). At **0** the rule never runs and the engine is the one before S116, bench signature included. Above 1 is the multi-depth form with a flat margin |
| `CorrHistMax` | 47 | 0 to 99 | the pawn correction table's largest correction, in the evaluation's own units (S099). The search keeps, per side to move and pawn structure, a running average of how far its own score landed from the raw static evaluation, and adds it -- never more than this either way -- to the static evaluation every main-search node reads: the improving flag, reverse futility, razoring and the futility estimate. What the table stores in its evaluation field, and what the average learns from, stay the raw number. Learned only at a node out of check whose best move takes nothing -- a fail-low's best move is only its highest upper bound, so a capture there does not stop it -- whose score is not a mate, and whose bound agrees in direction with the difference; cleared by `ucinewgame`. Half a pawn at the seed's weights, when a pawn was 94, a seed to be fitted here; the range's top is one pawn, `PAWN`, and moved to 84 with S083's refit and to 99 with S126's, the seed staying where it was. **At 0 the correction is off** and the engine is the one before S286, which relanded S099's correction |
| `CorrHistWeightCap` | 144 | 1 to 256 | how far one observation moves the pawn correction's average, out of 256 (S099): `(depth + 1)^2` at the node's remaining depth, capped here. 144 is `(11 + 1)^2`, full weight from this engine's median remaining depth up. At 256 an entry is the newest observation alone |
| `NullMoveBase` | 3 | 0 to 16 | the constant part of the null move reduction |
| `NullMoveDivisor` | 6 | 1 to 64 | the depth-dependent part: the reduction is `NullMoveBase + depth / NullMoveDivisor` |
| `LmrBase` | 113 | 0 to 400 | late move reduction, the constant term of the log fit, in hundredths. 113 is 1.13 |
| `LmrDivisor` | 182 | 1 to 2000 | late move reduction, the divisor of the log term, in hundredths. 182 is 1.82 |
| `LmrRoundBias` | 0 | 0 to 1023 | the reduction's rounding rule. The reduction is summed in **ticks of a ply** — 1024 of them to the ply, a compile-time constant beside `build_lmr_table` in `src/search.cpp` — and turned into whole plies once, as `(ticks + LmrRoundBias) >> 10`, so this value is the rule and not a coefficient of it: **0 floors**, which is what the engine did before this parameter existed, and it is both the off value and the shipped default: at 512 — round-to-nearest, the value the range's midpoint asks for — the engine loses a mate the fast suite guards, and so does every bias from 1 tick upward with the history term live. 1023 rounds up. At `LmrRoundBias` 0 the reduction the engine takes is the one it took before S236, so the only change this parameter's step makes to play is the history term below |
| `LmrCutNode` | 1 | 0 to 2 | plies added to the reduction at a node the search predicts will fail high. The prediction is the published node-type alternation -- the root is a PV node, the first child of a PV node is a PV node and every later one is scouted as a CUT node, the first child of a CUT node is an ALL node, children of ALL nodes are CUT nodes. 0 switches the term off |
| `LmrNotImproving` | 1 | 0 to 2 | plies added where the side to move is **not** better off than it was two plies ago. The asymmetry is deliberate: there is no term for improving, and reducing less when improving is the direction that failed where it was tried. 0 switches it off |
| `LmrTtCapture` | 1 | 0 to 2 | plies added where the transposition-table entry's own move is a capture, which says the node is tactical and the quiet being reduced is not what it is about. The move under the table is quiet by that rule's own eligibility. 0 switches it off |
| `LmrPv` | 1 | 0 to 2 | plies **subtracted** at a principal variation node, whose line gets reported and played. The only negative term of the four, and the only one the shallow-depth pruning gate never sees -- a PV node is not a pruning node. 0 switches it off |
| `LmrNoTtMove` | 1 | 0 to 2 | plies added where the transposition-table entry carries no move at all -- either there is no entry, or there is one that quiescence wrote without a move, which since S094 is the only way a moveless entry is made. Nothing has searched this node properly yet, so it is cheaper than its depth claims and its late quiets are reduced one ply more. 0 switches it off, and at 0 the engine is the one before S095 |
| `LmrDeeperMargin` | 42 | 0 to 94 | how far a reduced move's zero-window score must clear the node's own best score so far before the re-search is run **one ply deeper** than the move would otherwise get; everywhere else the re-search runs at the depth the move would have got anyway. In chesso's material scale: 94 was a pawn at the seed's weights (84 since S083's refit and 99 since S126's, the range kept), and the range's top is the point past which the decision would rest on more material than a pawn of window at those weights. The range top is **not** an off value: the best score sits below alpha at every scout node, so the condition still fires there. A second path that ran the re-search one ply *shallower* shipped beside this one until 2026-09-18 and was removed after an SPRT bisection attributed a measured loss to it |
| `LmrDeeperMinReduction` | 2 | 1 to 126 | the smallest reduction the deeper re-search will act on. 1 is the bare form, which the site already guarantees and which the published record measured negative; **126 switches the whole rule off**, being above every reduction the clamp to `[0, child_depth - 1]` admits, and the engine is then the one before S098 verdict 3 |
| `LmpBase` | 935 | 0 to 27000 | late move pruning: the constant term of the move count past which the quiet stage is abandoned, in **hundredths of a move**, so 935 is 9.35. Doubled when the side to move is improving. 27000 is `MAX_MOVES` in hundredths and switches the rule off |
| `LmpDepthCoeff` | 0 | 0 to 27000 | the same count's coefficient on the reduction-adjusted depth, in hundredths. Non-negative by purpose: a negative one prunes harder the deeper the node, which inverts the mechanism. It ships at the floor because chesso's own census of where quiet cutoffs happen found the count *falling* with depth (S109) |
| `LmpMaxLmrDepth` | 3 | 0 to 16 | the reduction-adjusted depths late move pruning covers: the rule reads `lmr_depth < LmpMaxLmrDepth`, so **0 switches it off** and the value counts the depths, rather than naming the last one |
| `FutBase` | 136 | 0 to 48000 | futility pruning: the constant term of the margin added to this node's static score before it is compared with alpha. Seeded at 147 with `FutSlope` 170, which put the depth-1 margin at a minor piece and the depth-2 margin at a rook in chesso's own material scale; S261's lane fitted 136 and 182 |
| `FutSlope` | 182 | 0 to 2000 | the same margin's coefficient on the reduction-adjusted depth |
| `FutMaxLmrDepth` | 16 | 0 to 16 | the reduction-adjusted depths futility pruning covers, read as `lmr_depth < FutMaxLmrDepth`; 0 switches it off |
| `HistPruneCoeff` | 612 | 0 to 16384 | history pruning: a quiet whose butterfly history is below `-HistPruneCoeff * lmr_depth` is skipped. This project's own SPSA fit at S222, from the 576 it shipped as, which was the midpoint of the region `QuietHistoryMax/64` to `QuietHistoryMax/8` |
| `HistPruneMaxLmrDepth` | 11 | 0 to 16 | the reduction-adjusted depths history pruning covers, read as `lmr_depth < HistPruneMaxLmrDepth`; 0 switches it off |
| `SeeQuietCoeff` | 18 | 0 to 10000 | quiet SEE pruning: a quiet whose exchange evaluation loses more than `SeeQuietCoeff * lmr_depth * lmr_depth` is skipped. In `see_value`'s scale, where a pawn is 100 — not `piece_value`'s, where it was 94 at the seed's weights (84 since S083's refit, 99 since S126's) |
| `SeeQuietMaxLmrDepth` | 10 | 0 to 16 | the reduction-adjusted depths quiet SEE pruning covers, read as `lmr_depth < SeeQuietMaxLmrDepth`; 0 switches it off |
| `SeeCaptureCoeff` | 50 | 0 to 10000 | capture SEE pruning: a capture whose exchange evaluation loses more than `SeeCaptureCoeff * lmr_depth` is skipped. Linear in the reduced depth where the quiet margin is quadratic, which is the pair of shapes the wiki publishes. In `see_value`'s scale, where a pawn is 100 |
| `SeeCaptureMaxLmrDepth` | 9 | 0 to 16 | the reduction-adjusted depths capture SEE pruning covers, read as `lmr_depth < SeeCaptureMaxLmrDepth`; 0 switches it off |
| `SeeLmrExtra` | 1 | 0 to 3 | how many plies a move the exchange evaluation says loses material is reduced by on top of late move reduction's own. Capture or quiet, inside that rule's eligibility -- past the third legal move, never in check, never on a checking move, never on a promotion. A capture is not reduced by late move reduction at all, so on a capture this is the whole reduction. 0 switches it off |
| `SeExtend` | 1 | 0 to 1 | whether the singular-extension block runs at all. At **0** no verification search is made and no move is extended, and the engine is the one before S097 — the off value the four settings below do not have between them, because `SeMinDepth` at its own range top still fires at every depth above 16. It is a verdict switch and not something to tune |
| `SeMinDepth` | 6 | 4 to 16 | the shallowest remaining depth a singular extension is looked for at. The node's table move is set aside and the node searched again at about half depth against a window below the entry's score; if every other move fails under that window the table move is searched one ply deeper. The floor is where the halved search still keeps a real ply; the top is where the rule reaches only the last iterations of a search. **No value in this range switches the feature off** — at 16 it still fires at every depth above 16 |
| `SeTtDepthMargin` | 2 | 0 to 8 | how far below this node's remaining depth the table entry may have been searched and still be trusted to name the move worth verifying: the rule wants `entry depth >= depth - SeTtDepthMargin`. At 0 only an entry as deep as this search counts |
| `SePlyFactor` | 5 | 2 to 8 | the explosion cap on the extension: no verification is run at a node whose ply is at or above `SePlyFactor * depth`. An extension adds depth, so a line that keeps extending is bounded by this first and by the hard ply wall second |
| `SeMarginPerDepth` | 1 | 1 to 18 | how far below the entry's score the verification window sits, per remaining ply: `singular beta = entry score - SeMarginPerDepth * depth`. In chesso's material scale, where a pawn was 94 at the seed's weights (84 since S083's refit, 99 since S126's), so 18 is the value at which the margin reaches two of those pawns at `SeMinDepth`'s seed of 10. **No off value is in this range** and the verification depth, `(depth - 1) / 2`, is not an option at all |
| `SeMultiCut` | 1 | 0 to 1 | whether the same verification search may also **return**. At 1, the value since S097's second verdict, a verification that fails high at or above this node's own beta ends the node there and hands back **the score that search found** — never `singular beta` itself, never at a PV node, never a value inside the mate band, and never against a beta inside the negative mate band. The node searches no move of its own, so this is pruning and not ordering. At **0** the branch goes and nothing else does: the verification still runs and still extends, and the engine is the one S097's first verdict landed. The two halves of S097 are separate changes with separate measurements and this is the switch between them |
| `ProbCut` | 1 | 0 to 1 | whether the ProbCut block runs at all (S113). At **1**, at a node off the principal variation, not in check, not at the root, outside S097's verification search, at a remaining depth of at least `ProbCutMinDepth` and above `ProbCutDepthOffset`, with beta above the losing mate band and the bar `beta + ProbCutMargin` below the winning one, every capture and promotion the exchange evaluation does not write off is tried against a bar `beta + ProbCutMargin`: a zero-window quiescence first, and only where that holds, a search of the capture's reply at `depth - ProbCutDepthOffset`; a capture that leaves a board `is_insufficient_material()` calls dead (king against king, or one minor piece against a bare king; narrower than the laws, as the function's own comment says) is answered as the draw with neither search (S244). One that clears the bar ends the node with its score, stored in the table as a lower bound at the depth that search proved for the node, `depth - ProbCutDepthOffset + 1`. Skipped where the table already holds an upper bound or exact score under the bar at least that deep. At **0** the block is not entered and the engine is the one before S113, bench signature included. A verdict switch, not a setting to sweep |
| `ProbCutMargin` | 87 | 0 to 2000 | how far above beta the shallow search must come back, in the evaluation's own units (a pawn was 94 at the seed's weights, 84 since S083's refit, 99 since S126's). Seeded by the ProbCut paper's own method run over this engine's own positions: the spread of a depth-8 score around its depth-4 prediction, 48.98, taken at one standard deviation (`adocs/data/S113_probcut_fit.tsv`), 49, and fitted by S261's lane to 87. At 0 the bar is beta itself. No value switches the rule off -- at the top the preliminary quiescence still runs; `ProbCut` 0 does |
| `ProbCutDepthOffset` | 3 | 2 to 8 | the capture's child is searched at `depth - ProbCutDepthOffset`, so counting the capture the ProbCut search is `ProbCutDepthOffset - 1` plies shallower than the node. Seeded at 5 so that at the minimum depth 8 the pair is the ProbCut paper's (4, 8), the pair the margin was fitted on; S261's lane fitted 3 beside `ProbCutMinDepth` 6 |
| `ProbCutMinDepth` | 6 | 3 to 10 | the shallowest remaining depth ProbCut is tried at, seeded at the paper's check height of 8 and fitted by S261's lane to 6. The block also needs `depth - ProbCutDepthOffset` to be at least 1 |
| `LazyEvalMargin` | 300 | 0 to 2000 | the largest correction the lazy evaluation's expensive terms are allowed to apply; 184 from S085 until S122's king safety family re-derived it from its own fitted spread (DEC-324, DEC-353), 275 until S126's refit decided 300 by its margin's fixed point (DEC-371 (6)) |
| `AspirationMinDepth` | 2 | 2 to 64 | the first iteration searched in a window around the previous score. Below it the root window is the full one. Cannot be 1: depth 1 has no previous score |
| `AspirationDelta` | 21 | 1 to 2000 | the window's half-width in centipawns at the first attempt of an iteration |
| `AspirationMaxDelta` | 437 | 1 to 48000 | where widening stops and the iteration is repeated with the full window instead |
| `AspirationWidenPct` | 155 | 100 to 400 | what each failure of the root's window multiplies its half-width by, in percent, and never by less than one centipawn more: at 200 the band doubles, as it did from S021 until S261's lane fitted 155. The centipawn is what keeps the schedule finite at 100, where the product alone would never grow the band. Swept at 150, 200 and 300 over 300 positions with `AspirationFailLowPull` at 2 (S115); no ratio led 200 on every sample. Fitted by S261's lane to 155 |
| `AspirationFailLowPull` | 3 | 0 to 4 | how far a root search that fails low brings the top of the window down toward its bottom before the bottom is pushed below the returned score, in quarters of the window (S115): at **2**, its seed, the top comes down half the window, to the old centre on a first failure; at **3**, what S261's lane fitted, three quarters; at 4 it lands on the old bottom. Never applied to an infinite bound -- a mate score, or a band past `AspirationMaxDelta`, goes to the full window instead. **At 0 the pull is off** and the engine is the one before S115, bench signature included. Seeded at the range's midpoint, 2, and fitted by S261's lane to 3 |
| `TmSoftPercent` | 60 | 1 to 100 | time management: the soft limit, as a percentage of the allocation for this move. Another iteration is begun only below it |
| `TmHardPercent` | 300 | 100 to 1000 | the hard limit, as a percentage of the same allocation. A timer is armed at it and it stops the search inside an iteration. Never above what the clock has |
| `TmSuddenDeathPercent` | 5 | 1 to 100 | with no `movestogo` on the `go` line, the share of the remaining clock the allocation starts from |
| `TmIncrementPercent` | 50 | 0 to 100 | how much of the increment is added to that allocation |
| `TmStabilityMax` | 8 | 0 to 126 | the most consecutive iterations with an unchanged best move that the soft limit is discounted for. 0 switches the discount off |
| `TmStabilityPercent` | 4 | 0 to 50 | how much each of those iterations takes off the soft limit |
| `TmFallingMaxCp` | 100 | 1 to 2000 | the fall in score since the previous iteration that earns the whole extension. Linear below, flat above |
| `TmFallingPercent` | 50 | 0 to 400 | the whole extension, as a percentage added to the soft limit |
| `TmScaleMinPercent` | 30 | 1 to 100 | the floor on the scaled soft limit, as a percentage of the unscaled one. 100 switches the stability discount off. Since S132 it is the floor on the **product** of the three scalers, not on the two above alone |
| `TmNodeBasePct` | 120 | 100 to 400 | the third scaler's level: the soft limit is multiplied by `(TmNodeBasePct - share) * TmNodeScalePct / 100`, where `share` is the percentage of the root's own nodes that went under the move about to be played. Below 100 the factor would go negative at a share near 100 %; at the range top the neutral share sits above every share there is and the rule can only grant time |
| `TmNodeScalePct` | 151 | 0 to 300 | that factor's slope, and the whole swing: the factor moves by exactly this many points across the full range of shares. **0 switches the rule off** and is a real off value rather than a range end that looks inert — the formula alone would read 0 there, so the factor answers 100 at 0 before it computes anything. At 300 one point of a percent-resolution input moves the limit by three |
| `TmNodeMinDepth` | 2 | 0 to 64 | the shallowest completed iteration whose node distribution the rule believes. Below it the soft limit is the two scalers above alone, while the share is still measured. 0 is no gate at all |

## Commands

Standard UCI: `uci`, `debug`, `isready`, `setoption`, `register`, `ucinewgame`,
`position`, `go`, `stop`, `ponderhit`, `quit`.

**A line ends at `\n` or at `\r`**, as UCI allows ("'\n' can be 0x0d or 0x0a0d
or any combination depending on your OS"): `\n`, a lone `\r`, `\r\n` and `\n\r`
each end a line. A pair reads as a line and then an empty one, and an empty line
is no command and gets no reply. A line is read when its end arrives, so a line
ending in a lone `\r` is answered at once, not when a next byte comes. When the
input ends, a last line with no line end is still read. Neither byte is ever
inside a line: `isready\rfen` is the two lines `isready` and `fen`.

**Tokens are separated by any run of white space**, as UCI allows ("arbitrary
white space between tokens is allowed"): a space, a tab, or any of `\n`, `\v`,
`\f` and `\r`, the six bytes C's `isspace` counts, and a run at either end of a
line is dropped. `go<TAB>depth<TAB>5` is `go depth 5`. A line read from the input
holds no `\n` or `\r`, since either byte ends it (above), so the `\r` of a
Windows line end never reaches a token. A command that reads several tokens
as one text -- `setoption`'s name and value, `position fen`'s fields -- puts
them back together with one space each, so a run of white space inside it, a
tab included, reads as one space: `setoption name Book File value
/a/My<TAB>Books/x.bin` names `/a/My Books/x.bin`. Until S354 only a space
separated two tokens and a tab joined them into one, so `go<TAB>depth<TAB>5`
named no command and was dropped without a word, and a tab inside a value was
kept as a tab (2026-12-01_adversarial-F08).

`ucinewgame` **joins any running search, puts the board back on the start
position with an empty move history, clears the transposition table and the
pawn correction table, drops the proved mate line, and re-opens the book for a
new game** — `reset_for_new_game` in `src/chesso.cpp`. Nothing set by
`setoption` is touched: the `Hash` size, `OwnBook`, `Best Book Move` and `Book
File` survive it. The killer, history and counter-move tables and the pawn table
(S118) are per `go` and have nothing to reset; the pawn correction table (S099) is per game, learns
across every `go` until the next `ucinewgame`, and is also cleared by `test`
wherever `test` clears the transposition table, and by nothing else -- not by
`clean-tt`, not by `position`. `bench` runs the same reset between its
positions, which is what makes its total independent of the order they are
searched in.

`go` understands `depth`, `movetime`, `nodes`, `wtime`, `btime`, `winc`, `binc`,
`movestogo` and `infinite`.

`go infinite` answers `stop` and **nothing else, whatever else the line
carries** (S210). `infinite` clears every finite limit on the line — `depth`,
`nodes`, `movetime` and the clock — and the search is then held open after the
depth loop ends, so a root with no tree to search does not answer either. Until
S210 `go infinite depth N` and `go infinite nodes N` printed `bestmove` at once,
and so did `go infinite` on a root whose tree collapses: a dead draw by
insufficient material, a stalemate, a checkmate. The protocol's words are "do
not exit the search without being told so in this mode".

`movestogo 0` means **sudden death**, which is what a GUI sends when no move
boundary is coming, and is not read as one move left (S210). Anything below 0
means the same. The allocation is then a share of the clock, as the
`TmSuddenDeathPercent` row below describes, rather than the whole clock less
the move overhead.

A `go` limit that is not a whole integer is **refused** — the token is dropped,
the rest of the line is still read, and the search still answers — on the UCI
channel in every build, in one of two shapes (S210):

```
info string refused [go <token>] <value>, not an integer
info string refused [go <token>] <value>, out of range
```

The first is for a value `go` cannot read in full (`0x4`, `4abc`, `4.5`,
`1e6`, `+5`); the second for a well-formed integer no `long long` can hold. A
leading `+` is refused the same way `Hash` refuses `+64`, and for the same
reason: `std::from_chars` does not read a sign it was not asked for, and
`std::stoll` read `+5` as 5 until S210. A whole
integer outside a field's own range is neither: it is still clamped, so
`depth 999` searches to the maximum depth and `depth -3` to depth 1, both in
silence. `bench <depth>` and `test <depth>` read their argument the same way
and name themselves the same way, as `[bench depth]` and `[test depth]`.

`go mate`, `go searchmoves` and `go ponder` are **accepted and ignored**, with a
warning in the log. UCI says to ignore what is not implemented, and the rest of
the line still carries the time control. A GUI asking for a mate search gets a
normal search.

`position` takes `startpos` or `fen <four to six fields>`, either of them
optionally followed by `moves`. The halfmove and fullmove clocks may be omitted
and default to `0 1`, which is what Stockfish, cutechess and python-chess
accept too; reading stops at `moves`. A FEN with fewer than four fields, or one
that does not load, is **refused and ends the command there**, with the engine
on the position it had -- board, history and every move applied since the last
`position` -- so the moves after a refused FEN are never applied to a board they
were not meant for. The two clocks are digits only, no sign. A fullmove number
of 0 does not load, and neither does a halfmove clock above 255 or a fullmove
number above 65535: the board holds the clocks in 8 and 16 bits, and a number
they cannot hold is refused, never cut down. Until S353 a larger fullmove number
was cut to its low 16 bits, so 70000 loaded as 4464 without a word. The refusal
is one `info string` line on stdout, in one of the six shapes below -- two from
S176, two from S208 and two from S223:

```
info string refused [position fen] <fen>, fewer than four fields
info string refused [position fen] <fen>, does not load
info string refused [position fen] <fen>, more than 16 pieces of one colour (<n> white, <n> black)
info string refused [position fen] <fen>, a pawn on rank 1 or rank 8
info string refused [position fen] <fen>, other than one king of each colour (<n> white, <n> black)
info string refused [position fen] <fen>, the side not to move is in check
```

**The `moves` list follows the same rule** (S210). A token that does not parse,
one that is not legal on the board it arrives at, one the move history has no
room for, and a move of Black's from a fullmove number of 65535 each **end the
whole command**, with the engine on the position it had before the command —
the moves already applied by this line included. The refusal is one `info
string` line on stdout, in one of four shapes:

```
info string refused [position moves] <move>, does not parse
info string refused [position moves] <move>, not a legal move here
info string refused [position moves] <move>, the move stack is full at 4871 plies
info string refused [position moves] <move>, the fullmove number would pass 65535
```

Until S210 such a token was skipped and the rest of the list applied over the
hole, with nothing said about it in the shipped binary, so `position` could end
on a board the GUI had not sent and every later `bestmove` was answered for a
position the engine had not been given.

**A `moves` list is never applied to a board the line did not load** (S351). A
token that is not a base -- not `startpos`, `fen` with its fields, or one of the
names under "Non-standard position shortcuts" -- is ignored, as UCI asks, so a
line that loads a base anywhere in it plays exactly as it always did:
`position startpos junk moves e2e4` plays e2e4 from the start position, and
`position junk startpos` is the start position. After `fen` a token is a FEN
field, not a stray one, until `moves` or six fields: `position fen <four
fields> junk moves ...` reads `junk` as the halfmove clock and is refused as a
FEN that does not load, as it always was. A line that reaches `moves`, or its
end, with **no base loaded** is **refused whole**, with the engine on the
position it had before the command, and the refusal is one `info string` line
on stdout, in one of two shapes:

```
info string refused [position] <token>, not a base
info string refused [position] <token>, no base given
```

The first names the first token that is not a base, the one the line most
likely meant as its base: a misspelling such as `startpoz`, or `Fen` (the
protocol makes only option names case-insensitive, so `Fen` is not `fen`). The
second is for a line with no such token: `position moves ...`, which names no
board to play the list on and is not a form the protocol has, and a bare
`position`, where `<token>` reads `(none)`. A bare `position` leaves a running
search alone, as it always did; every other refused line stops it first, as
any `position` does, so a `go infinite` answers its `bestmove` at the refusal.
Until S351 a line that loaded no base said nothing, and its `moves` were
applied to the board the engine was already on: after `position startpos moves
e2e4`, `position startpoz moves e7e5` left the position after 1. e4 e5
(2026-12-01_adversarial-F05). UCI says to ignore an unknown token, which
covers dropping it, not playing the list that follows it on a board the line
never named.

**Nothing else the command would have changed is changed either.** A refused
`position` does not move the base the engine remembers and does not put the
opening book back on for the line it refused. The remembered base is the
`startpos` or FEN, without its moves, that the engine last loaded: the start
position when it starts and after `ucinewgame`, the last position `bench` or
`test` searched after either, and otherwise the base of the last `position`
that played in full. A `position` whose base differs from it is a new base,
and still does both, but only once the whole command has played.

**No `position` clears the transposition table** (S271, DEC-264). Until S271 a
new base cleared it too, so a client that sends the current board as a bare FEN
every move, or moves its base after each capture or pawn move, searched every
move on a cold table: over 8653 positions of 200 self-play games that cost
+21.8 to +26.8 % nodes to the same depth for a bare FEN each move
(`adocs/data/S271_replay.md`). The table is cleared by `ucinewgame`,
`clean-tt`, `bench`, any accepted `setoption name Hash`, which reallocates it,
and `test`, before each of its positions that is a new base, which keeps its
output what it was before S271 — and by nothing else. UCI gives new-game
signalling to `ucinewgame`, and an entry kept from an earlier game holds its
place no longer than one kept from earlier in the same game. Since S119 the
table is clusters of three entries, and a store of a position its cluster does
not hold always lands: it replaces the entry worth least, its depth less two
plies for every search since it was written. The search counter is 16 bits and
comes round every 65535 searches, so an entry untouched for exactly that many
(or a multiple) is weighed as current for that one search. It still gives way
to a store of another position whenever it is the least worth; a store of the
same position that is shallower than it is refused for that search, the rule
a same-position store follows within any one search. Until S119 the counter
was 8 bits, the slot was one entry, and such an entry refused every shallower
store, of any position, for the search. To search a position cold, send `ucinewgame` first.

**The bound is 4871 plies**, which is `HISTORY_MAX_SIZE - MAX_PLY - 1`: the
move history holds 5000 entries and the search needs `MAX_PLY` of them above
whatever the command left, so a line that fills the history to the brim leaves
a position the search cannot play a move in. 4871 plies is 2435 moves, several
times the longest game the 75-move rule allows.

**The fullmove number stops at 65535**, the largest a FEN loads. Black's move
raises it, so from 65535 that move would take the 16-bit field back to 0 and
`fen` would print a FEN the engine refuses to load. A `moves` list refuses that
move instead, before it is tried: with Black to move at 65535, every move token
is refused this way, a legal move or not, unless it does not parse or the
history has no room for it, which are refused for that first. White's move from
65535 plays and leaves the number where it is. No game reaches this: a `moves`
list stops at 4871 plies, so only a FEN given a fullmove number near the limit
can arrive there. A search from such a position is not affected: it reads no
fullmove number, and every move it tries it takes back, so `fen` after `go`
prints the FEN it had.

The **halfmove clock saturates at 255** rather than wrapping, for the same
class of input: a line of 256 or more reversible plies used to take the field
back to 0, which switched off both the fifty-move draw and the repetition
window at once. A FEN whose halfmove field is above 255 is still refused rather
than saturated.

**The last four shapes are refusals of a well-formed FEN, and they are the only
four placement rules the engine enforces.** The first two are S208's,
2026-09-11. More than 16 pieces of a colour is refused because the move buffer
is sized for legal chess: a placement with 27 pieces of one colour generates 277
moves into a 270-entry array on the stack and aborted the shipping binary. A
pawn on rank 1 or rank 8 is refused because the passed-pawn evaluation indexes a
six-entry table by the pawn's rank and has no entry for either back rank. Both
were reachable from this command in every released build, and neither is
reachable from legal play or from any GUI.

The last two are S223's, 2026-09-13. **Other than one king of each colour** is
refused because a side with no king has no square for the attack test to run
from, and three places in the engine carried a branch for that state rather than
a rule. **The side not to move in check** is refused because it is a position no
game reaches -- the previous move either left its own king attacked or was made
while it already was -- and because the moves it licenses include capturing a
king: `position fen 7k/8/8/8/8/8/8/K6R w - - 0 1 moves h1h8` was accepted in
every build up to 2026-09-13 and left `7R/8/8/8/8/8/8/K7 b - - 0 1`, the black
king gone. Two kings on adjacent squares are refused by the same test and are
not a separate rule: each attacks the other, so whichever side is not to move is
in check. The test is the engine's own, run from the king of the side that is
not to move.

**Legality at large is still not checked beyond those four.** Pawn counts below
16 a side are not checked, promoted-piece plausibility is not checked, the
number of pieces giving check is not checked, and no position is tested for
being reachable from the start of a game. The engine plays all of those
correctly.

`position empty` was a valid command until 2026-09-13 and is gone: it loaded a
bare board, which the one-king-a-side rule no longer accepts.

A FEN carrying a castling right or an en-passant square the board cannot
support is **accepted with that field cleared**, not refused. A right survives
only if the king and that rook are still on their own squares, and an
en-passant square survives only if it is on rank 6 for White to move or rank 3
for Black, its own square is empty, the enemy pawn that would be captured is
standing behind it, **and a pawn of the side to move stands where it could
actually play the capture** (S042, 2026-09-12). The last condition is the
X-FEN reading: pseudo-legal, so a pin that would make the capture illegal does
not clear the field. Nothing is reported back over UCI; the position simply
loads without the field. Stale rights and stale en-passant squares are common
in books, converted games and GUI output, and until 2026-08-22 the engine
believed them and corrupted its own board playing the moves they licensed; an
en-passant square nothing could actually capture survived that fix and is
cleared only from S042 on, because it is not an in-play corruption but a wrong
key -- two positions differing only by an uncapturable en-passant square are
the same position and must hash the same, or a repetition can go undetected.

`ponderhit` is accepted; pondering itself is not implemented.

`debug on` and `debug off` are accepted. The flag is recorded and currently
changes nothing.

### What a search prints

One `info` line per finished iteration, then one `bestmove`. An iteration that
was cut short reports too, if it already has a line to play.

```
info score cp 121 time 2 depth 6 nodes 6258 nps 3037864 hashfull 2 pv c3d5 e7d7 d5f6 g7f6 g5d2 c6d4
bestmove c3d5
```

**The fields above are the whole set, in that order, and the example is the
specification of it rather than an illustration.** `score` is always first and
`pv` always last, since `pv` runs to the end of the line; a search's `info` line
carries no other field — no `multipv`, no `currmove`, no `seldepth`, no
`tbhits`; `hashfull` joined the set in S119, between `nps` and `pv`. `info
string` is a different line and not a field of this one: it carries the
refusals and the book message documented elsewhere in this manual, never a
score or a pv. Adding a field here, dropping one or
reordering them is a surface change: `test_uci_surface` reads the field names
off a fixed-depth search and off the example line above and requires both to
match the golden it carries, so the change fails there until this section is
rewritten with it (S213, DEC-184).

| field | meaning |
|---|---|
| `score cp N` | centipawns, from the point of view of the side to move. `score mate N` instead when a mate is found, `N` in moves |
| `time` | milliseconds since this search started, not since this iteration started |
| `depth` | the deepest iteration that **finished**. An iteration cut short repeats the previous depth and the previous score, because neither of an unfinished iteration's own figures means anything. The `pv` beside them is still the line that will be played, so the score and the line can come from different iterations; where the score is a mate the line is completed against it, so the pair does not claim a mate the line does not reach. A cut-short line the completion leaves shorter than the mate needs, or at or past that distance without a checkmate there, gives way to the last completed depth's line when that line starts with the same move and is checkmate at the distance (S202, S295); otherwise a short one is printed short and a wrong one is cut to one ply under the distance, never below the move played (S295). `bestmove`'s `ponder` is the second move of the line printed (`iterative_deepening_search()`). The finished depth's mate score could claim a mate shorter than the position's until S296, from a node that had skipped moves ("Known bugs and limitations", the entry on a mate distance shorter than the position's own value) |
| `nodes` | nodes searched in this search, counting every iteration. It never falls between lines. Subtract two successive lines for one iteration's own count |
| `nps` | `nodes` over `time`, both for the whole search |
| `hashfull` | permille of the transposition table this search has written, read after the iteration off its first 1002 entries (334 clusters of three), which a uniform hash fills at the rate of the rest. Entries an earlier search wrote are not counted, so it starts near 0 on every `go` and does not reach 1000 just because the table has been in use. Since S119 |
| `pv` | the line the engine will play, and `bestmove` is its first move. With `score mate N` it reaches the mate — 2N - 1 plies for a mate this side delivers and 2\|N\| for one it receives, ending on the position that is checkmate — **or it is left short, and never wrong**: the line is rebuilt from the transposition table after the search and published only if that walk ends in checkmate at exactly the claimed distance, so an entry the table no longer holds leaves the short line the search produced rather than a line that does not deliver; and a line at or past the distance that is not checkmate there is cut to one ply under it after a finished iteration (`search()`), and after one cut short gives way or is cut as the `depth` row says (S295) -- all but beside `mate 1`, where a wrong one-move line has nothing to cut. Measured at 8 short lines from 1 search in 3000 games (DEC-150) |

`bestmove 0000` means no legal move at all. A search cut off before it finished
even one move still answers with a legal one — including a search cut inside
its very first iteration, which then reports `depth 0` or prints no `info` line
at all before the `bestmove` (S210).

`bestmove` carries `ponder <move>` when the last `pv` printed has a second
move, and that move is it: taken from the line the search returned, and, where
a search cut short beside a mate prints another line -- the completed depth's,
or one cut below the distance -- from the line printed
(`iterative_deepening_search()`; S202, S295). The answer to a search cut off
before its first move (S210, above) carries none. Since S295 a cut-short line
beside a mate that the rebuild extends from one move also gets a `ponder`,
where it had none; over S294's mined grid (12402 node-limited searches, 4110
of them ending on a cut-short line beside a mate) and the S170 grid (2043, 62)
no `ponder` was added or removed, and it changed in 13 searches, all one
position, from the cut-short line's second move to the completed line's
(`adocs/data/S295_census.txt`). Pondering itself is not implemented.

**`nodes` on the last `info` line can be under a `go nodes` budget**, and that
is not a shortfall. The budget bounds the whole search and the loop stops
starting iterations once it is reached, but an iteration that runs into the
budget is aborted, and an aborted iteration with no line to play prints
nothing — so the last line a GUI sees is the previous iteration's total.
Measured at `go nodes 5000`: 2917 reported (S195).

Until 2026-08-13 `nodes` was the current iteration's count and `time` the
current iteration's duration, so the count fell between depths and the
implied rate was several times too low. `nps` was not reported at all.

### Non-standard commands

Convenience only, not part of UCI. A GUI never sends these.

| command | what |
|---|---|
| `pb` | print the board |
| `fen` | print the current position as FEN |
| `help` | list commands |
| `test` | run the built-in self-test over seven positions. `test <n>` sets the depth, default 6 |
| `bench` | print the node signature — see below. `bench <n>` sets the depth, but only the bare form is the signature |
| `clean-tt` | clear the transposition table. Stops and joins a search in progress first, since S209 — it used to clear the table under the running search |

### The node signature, `bench`

`bench` searches eight fixed positions to a fixed depth and prints one number
that stands for the whole search tree. It is what every commit touching `src/`
carries in its message, and what `tools/gate.sh` checks the built binary
against. A change that moves the number changed the search; a change that does
not is behaviour-neutral.

It is reachable two ways, and both print the same number:

```
printf 'bench\nquit\n' | chesso        # over stdin, like any other command
chesso bench                            # on argv, the form OpenBench runs
```

`bench` runs synchronously, unlike `go`, so a `quit` written after it on the
same pipe is read only once it has finished.

The output is the `info` lines of each search, a `bestmove <move>` line after
each of the eight positions, and last, on its own line:

```
<nodes> nodes <nps> nps
```

`<nodes>` is the sum over the eight searches and `<nps>` is that total over the
summed search time, so the rate varies from run to run and the node count does
not. Two things fix the number and both are compiled in: the depth, and the
position set. Changing either changes the signature deliberately.

Three caveats, all of them about keeping the number comparable:

- **The table size is not fixed by the command.** A `setoption name Hash`
  before `bench` changes the count. The signature is the number a fresh
  process prints at the default 16 MB, which is what both invocations above
  give.
- **Single-threaded.** The search is single-threaded in every build
  (`Threads` has range 1 to 1), so there is no thread count to state.
- **Per standard library, for now.** The Zobrist keys come from
  `std::uniform_int_distribution<uint64_t>`, whose output is
  implementation-defined, so two platforms can disagree on the number without
  either being wrong. glibc and Apple libc++ have agreed on every count taken
  so far; until the keys are generated in-repo, a disagreement between
  machines is investigated before it is called a behaviour change.

Between positions `bench` does what `ucinewgame` does — clears the table and
the pawn correction table, drops any proven mate line — so each position is
searched cold and the total does not
depend on the order.

### Non-standard position shortcuts

`position` also accepts these names in place of `startpos` or `fen`. They are
the fixed positions the engine is developed and self-tested against, listed
here as the FEN each one loads. A GUI never sends them.

| shortcut | FEN |
|---|---|
| `kiwipete` | `r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1` |
| `killer` | `rnbqkb1r/pp1p1pPp/8/2p1pP2/1P1P4/3P4/P1P1P3/RNBQKBNR w KQkq e6 0 1` |
| `blocked` | `r2q1rk1/ppp2ppp/2n1bn2/2b1p3/3pP3/3P1NPP/PPP1NPB1/R1BQ1RK1 b - - 0 9` |
| `fine70` | `8/k7/3p4/p2P1p2/P2P1P2/8/8/K7 w - - 0 1` |
| `mate2w` | `4k3/Q7/8/4K3/8/8/8/8 w - - 0 1` |
| `mate2b` | `4K3/q7/8/4k3/8/8/8/8 b - - 0 1` |
| `3frep` | `2r3k1/R7/8/1R6/8/8/P4KPP/8 w - - 0 1` |

Two of these names changed in S211 and the old spellings are gone: `tricky` is
now `kiwipete`, which is what the Chess Programming Wiki calls that position
and what `tools/search_bench.py` already called it, and `cmk` is now `blocked`,
named for the two mutually blocked pairs of central pawns its FEN places -- d3
against d4 and e4 against e5.

## Known bugs and limitations

- **Single-threaded.** `Threads` exists but cannot be set above 1.
- **No pondering.** `go ponder` is ignored and `ponderhit` does nothing useful.
- **No mate search.** `go mate N` is ignored and becomes a normal search.
- **A reported mate distance can be longer than the position's own value.**
  Measured over 3000 games on 2026-09-02: one search reported `mate -9` for a
  position the same engine calls `mate -7` when asked with an empty table at
  depth 18, and holds at 7 to depth 24. The distance is *deliverable* — an
  18-ply line from that root ends in checkmate, and the engine prints it itself
  when the table is large enough — it is simply not the fastest mate. A
  depth-limited search naming a longer mate than the game value is ordinary,
  and the `pv` guarantee above still holds over it: a published line reaches the
  mate the score claims, or is left short rather than made wrong. S171 and
  DEC-127 measured this; finding the *shortest* mate is a search question and
  belongs to the reverse-futility entry further down.
- **A mate line can be shorter than the score's distance.** Not wrong, short:
  the line is published only when it reaches the mate, so the failure mode is a
  missing tail and never a line that does not deliver. It happens when the score
  is read back from the table at a depth too shallow to build its own line and
  the table no longer holds one — measured at 8 `info` lines from 1 search in
  3000 games at 8+0.08 on 2026-09-07. S202 (DEC-251) narrowed it in the
  reporting alone, no move or node changed: the rebuild now follows moves the
  table certifies at the owed distance before a bound entry's move, and a cut-off
  depth's line it cannot complete gives way to the last finished depth's line
  of the same move. On its test grid that took 33 short lines of 873 to 19; a
  3000-game count is owed. DEC-122 is the all-or-nothing rule that makes short
  the only failure, and DEC-150 the first measurement.
- **A reported mate distance shorter than the position's own value: closed
  since S296 (DEC-318).** Found by S294 and traced by S295
  (`adocs/data/S295_trace.txt`): a node that quiet SEE pruning and late move
  pruning had left searching only replies mated in one returned that mated
  score as its bound, and the table carried it to the root, so `ucinewgame`,
  Hash 16, `position fen 6rk/5rqp/p7/2P1p3/P3Q3/7n/1P4P1/R2R3K b - - 1 32`,
  `go depth 8` printed `score mate 4` where Stockfish reads mate in 5. Since
  S296 a node at which a shallow-depth rule skipped a move and every move it
  searched came back mated returns its own alpha, a bound that claims no
  mate (`negamax_at` in `src/search.cpp`); that search prints `score mate 5`
  at depth 8, `pv h3f2 h1g1 f2e4 d1d2 e4d2 g2g3 g7g3 g1h1 g3h4`, `bestmove
  h3f2 ponder h1g1`. Over S289's four mate sets, S294's grid of node-limited
  searches and the S170 grid, no reported mate is shorter than Stockfish's
  at 5000000 nodes, where the tree before S296 had 2 such iterations, 16
  searches and 28 (`adocs/data/S296_forms.txt`). What it cost there: S145's
  constructed root 76, a proved mate in 5, is reported by no iteration up to
  depth 21 -- each mating move is refuted by the defender's null move where
  nothing is proved, whose reduced search reverse futility and futility cut:
  the pass DEC-087 (e) left exposed and reverse futility's price in the entry
  below (`adocs/data/S296_root76.txt`). A shorter-than-true mate by another
  route is not excluded, only unmeasured.
- **No forward futility pruning, razoring or singular extensions.** These are
  planned, not present; see `adocs/plan.md`. *Reverse*
  futility pruning is present since S033 (2026-08-16): a node whose static score
  is a margin clear of beta is not searched. It cannot see a mate — that is what
  a static score is — so it is skipped at plies 0, 1 and 2,
  applies from ply 3 down, and only where 15 or fewer plies remain. That depth
  bound was 6 until S085 tuned it (2026-08-20); at 15 it no longer bounds
  anything this engine reaches, so the ply floor is the guard, and S145
  (2026-08-21) is the constructed set of proved mates the floor is measured
  against — 48 then, 82 since S168 on 2026-09-01: all 26 mates in two are found
  immediately, 12 of the 24 mates in three are found late or not at all, and
  2 of 16 at four and 0 of 16 at five (S250's reading, 2026-10-01). **Those
  last two counts are a price that has been measured and paid, not an
  oversight** (S148, 2026-09-09, DEC-158):
  the bound was swept over all sixteen values and 4 is the largest at which the
  set reports any mate in five, where it reads 52 of 82 exact against 39 and the
  deep classes read 7 of 16 and 1 of 16 — and 4 lost its SPRT at −7.31 ± 5.60
  nElo over 14808 games at 8+0.08. Finding these mates costs more rating than it
  returns at this control. The set is three motifs — a lone queen,
  a lone rook and two knights, each mating a defender that is materially ahead
  and frozen behind a blocked pawn wall — so the shapes the suite cannot speak
  for are listed in `DEV_MANUAL.md` (S155, S168). Since S293 the rule is also
  not tried where the table holds a shallower search of every legal move that
  found the side to move mated — the proof that stops the null move there
  since S292.
  *Aspiration windows* are present since S021 (2026-08-17): from depth 2 the
  root is searched in a band around the previous iteration's score, widened and
  repeated when the score falls outside it. The depth is `AspirationMinDepth`
  and the option table above is where its live value is documented; S085
  retuned it from the 5 S021 shipped. Since S115 a root search that fails low
  also brings the window's top down toward its bottom before the re-search
  (`AspirationFailLowPull`), and the ratio the band widens by is a parameter
  (`AspirationWidenPct`). Every re-search still runs at the iteration's own
  depth: the published companion that re-searches a repeated root fail-high a
  ply shallower was built and refused, because it made the fast suite's mate
  guards read their mates late (DEC-245).
- **The reported score is unreliable in both directions, and worst in pawn
  endgames.** Measured over 5582 moves in 98 games against Stockfish at 3000000
  nodes, after the evaluation constants were fitted (S028, 2026-08-11). Chesso's
  own score minus Stockfish's, mean and median: opening −1.5 / +6, early
  middlegame −24.3 / 0, late middlegame −40.3 / −4, endgame −3.5 / −1, pawn
  endgame **+204.3 / +227**. The typical move is close; the tail is not, and the
  90th percentile of the disagreement runs +111 to +423 depending on phase.
  Treat a reported score as an estimate with a wide tail, and treat one in a
  pawn endgame with real suspicion.
  Until 2026-08-11 this entry said the engine was optimistic in every phase, by
  +39 to +100 cp. That was measured on the hand-written constants and it no
  longer holds: fitting them removed the systematic optimism everywhere except
  pawn endgames, where it grew — on 22 moves, which is too few to be more than
  a warning. The constants moved again the same day, when mobility was added and
  all 781 of them were refitted (S034, +28.46 Elo), so even the figures above
  predate the current evaluation. From 2026-08-15 they predated it by one more
  generation: 817 of the 827 were refitted again on 2026-08-14 from a second
  corpus, generated by the stronger engine the earlier fits produced, and
  pasted the next day (S065, +21.10 Elo, its verdict on 2026-08-16). They have
  been refitted three times since, on that corpus deduplicated (S076,
  2026-08-17), on a new one (S083, 2026-10-25) and on S122's (S126, landed
  2026-12-11), and the piece placement, mobility, passed pawn, pawn structure
  and threat terms were each fitted on top of S083's between 2026-10-26 and
  2026-11-01. The phase-by-phase disagreement above has
  **not** been re-measured against any of these constants. The shape of the
  warning is what to keep: the typical move is close, the tail is wide, and a
  pawn endgame score deserves suspicion.
- **`Hash` is not always honoured in full, and two shortfalls are not
  reported.** The value is clamped to 1–4096 MB and used whole since S119 (it
  used to be rounded down to a power of two of entries, so Hash 16 bought 12
  MiB). If the allocation fails the engine halves the size in whole megabytes
  and retries, and if even 1 MB fails it runs **without a transposition table**
  rather than refusing to play. A `setoption name Hash` that ends either way
  says so in one `info string` line (see "Options"). Two cases are still not
  reported. The 16 MB table allocated at start-up, before any command is read,
  is halved or dropped the same way without a line on stdout. And an
  allocation the system grants but cannot back is not a failure the engine
  sees: Linux overcommits, so a mapping can succeed and run out of memory only
  when the search touches its pages, and then the out-of-memory killer ends a
  process instead of the table shrinking. A value that is not an integer in
  full is reported since S209 — see the two lines under "Options" above.
