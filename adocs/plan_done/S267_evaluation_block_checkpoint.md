id:         S267
goal:       before the final refit and tuning, a fixed drift match against the build S240 rated says whether the plan is on course for 3000, against a threshold written down on 2026-10-08, and a shortfall stops the order for a re-plan with the owner
accepts:    (1) the reference is `1680439`, the build S240 rated at about 2766 (`adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`), built from its commit and pinned; (2) the reading is one fixed 1000-pair match, 2000 games, at the harness's regime -- 8+0.08, Hash=16, `noob_3moves.epd` -- in S199's form, appended to a drift series of its own with `ref` and `regime` columns, the Elo point estimate and its 95 % half-width read from fastchess; (3) **the gate, fixed here before any evaluation family lands (DEC-258)**: G is that point estimate, HEAD against `1680439`, taken after S133 and before S126; G >= 232 continues the order; G < 232 stops it -- S126 does not start until the coordinator has put to the owner the shortfall in self-play Elo, the reserve candidates with their evidence and price, and a recommendation, and the owner has ruled; the network's timing is not among the options the coordinator offers (DEC-179); (4) one DEC-202 reading at 32+0.32, Hash=64 beside it, an estimate and never a verdict; (5) the boundary readings before it -- after S261's lane (S261's accepts) and after the capture-history family (the coordinator's block-boundary reading, `plan.md` "At each block boundary") -- use the same reference, regime and series and are recorded without action; (6) nothing here is a rating (DEC-108): no figure from it enters `adocs/specs.md`'s measured strength
touches:    adocs/data/ for the drift series and its readings, adocs/plan.md, adocs/status.md, tests/CMakeLists.txt (the gauntlet reader's self-test, 2026-12-01), adocs/specs.md (the gauntlet's R as a dated reading, DEC-369 (6))
excludes:   any rating run, which is S152's; any change to the harness or its book; reading a drift point as a verdict on any single change inside it
decisions:  DEC-258, DEC-108, DEC-143, DEC-179, DEC-202, DEC-366, DEC-369
closes:     2026-12-01_plan_adversarial-F01, 2026-12-01_plan_adversarial-F02, 2026-12-01_plan_adversarial-F08
blocks:
paused_by:
author:     the coordinator runs it; the pre-registration, scripts and readers by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
done:       2026-12-01 14:17 -- G +334.88 +/- 18.89 against 232, the order continues; the gauntlet played twice at 81db9a3, the first void on Stash v21.0's 9 of 668 forfeits and read nowhere, the second read over six anchors under DEC-370 (2) (Stash v21.0's 668 games removed, its 10 forfeits 1.50 %): R 3043.08, h_t 29.78 (t at 5), spread 71.1, DEC-366 (3) (a) by arithmetic; fitted line 3034.4 +/- 45.4 at 3000, near-mark mean 3042.77, beside; 32+0.32 on the drift's pair nElo 498.45 +/- 15.23, 1.055 +/- 0.047 of the 8+0.08 nElo, an estimate; 0 forfeits and DEC-363's bins STANDS on both fastchess.sh runs; records in adocs/data/S267_*, runs in chesso_S267_reading_2026-12-01.tar.xz; fast suite 62/62 in both builds (the tune build's three plant tests timed out under another agent's datagen and passed on a quiet machine), format clean

## Amended 2026-12-01, DEC-366 (and DEC-360 before it): read at S124's close, with a gauntlet and written outcomes

The coordinator's pointer; S344 writes the amendment in full. Accepts (3)'s clause "taken after S133 and before
S126" is replaced: the reading is taken on `achesso`'s HEAD when S124's part B has its verdict and the tree is
green (DEC-366 (1)). The threshold 232 and its rule do not move. Beside the drift point and accepts (4)'s 32+0.32
reading the step now takes one gauntlet in S152's form at 10+0.2 on S264's seven anchors, which `excludes:` used
to rule out; it is a reading and not the claim. It reports, beside the anchor mean and its half-width, the
per-anchor line, the fitted line's value at 3000 and the mean over the anchors within 200 of the mark (DEC-366
(2)). The three outcomes and what each does to the order are DEC-366 (3), written before a game.
`2026-12-01_adversarial-F02` (the rating script never asks its own candidate what it is) is fixed before the
gauntlet plays, or the pre-registration checks the candidate's identity by hand and says so.

## Amended 2026-12-01, DEC-369: accepts (6), and the readings made exact before a game

Accepts (6) above is replaced, as DEC-369 (6) words it: **R, with h, the spread and the per-anchor line,
enters `specs.md`'s measured strength as a dated reading at 10+0.2 that is expressly not the claim. G, the
32+0.32 figure, the fitted line's value, the near-mark mean and any self-play-to-list conversion do not enter
it.** The drift point and the 32+0.32 reading stay what (6) said they were: self-play, not ratings (DEC-108).
DEC-369 also rules, before a game: (1) h is t(0.975, n-1) s / sqrt(n) over the seven solves; (2) the day's
list rates the anchors, fetched before the first game, the 2026-10-12 ratings printed beside; (3) the gate
first, G < 232 stopping the order whatever R reads; (4) the 32+0.32 reading plays HEAD against `1680439`; (5)
the gauntlet and the drift point restart from zero after a stop, the 32+0.32 run is resumed under DEC-362
extended to it; (7) no commit from the gauntlet's launch until the last run ends. S349 landed (`5a3bfe4`), so
F02 is fixed before the gauntlet plays, and the pre-registration below keeps its own sha256 check beside it.

## The threshold, and where 232 comes from

Written 2026-10-08 with the plan, so no evaluation result can move it:

- **The mark needs about +234 on the list** from S240's 2766 (DEC-258 reads
  the claim as the gauntlet's point estimate, not its lower bound).
- **Self-play to list: 0.83**, the one transfer on record -- S240 measured
  +207 on the list where the kept verdicts' point estimates summed to about
  +250. Those were early-stopped SPRT estimates, which run high; a fixed drift
  match has no stopping bias, so its true transfer is probably higher than
  0.83 and this threshold errs toward stopping. 234 / 0.83 = **282** self-play
  Elo needed in total against `1680439`.
- **What comes after the gate is credited at 50**: a refit measured +21.10
  (S065) and +26.68 (S076) here, the first SPSA lane +21.02 (S085), and the
  speed steps a few Elo between them; the first fit's +188.74 (S028) was a
  one-time move and is not counted.
- **282 - 50 = 232.** Below it, the steps left cannot close the gap on the
  record's own numbers, and continuing would spend the refit and the final
  lane on a plan already short.

The figure is re-derived only by a decision, before the reading, never after.

## Why

The plan's sourced items do not reach the mark under the transfer the
record measured (DEC-258's arithmetic), and DEC-108 leaves no absolute
rating before S152. A drift match costs about an hour (2000 games at 2110 an
hour) and is the cheapest instrument that sees the sum. The owner chose this
form on 2026-10-08 over a mid-course gauntlet and over no checkpoint.

## Pre-registration, 2026-12-01 (prepared by the implementing agent; nothing played)

Written before any game of the three runs DEC-366 (1) reads. `adocs/data/S267_reading.sh` is
the runner and its header carries the same figures; `adocs/data/S267_gauntlet_reading.py` and
`adocs/data/S267_bins.py` are the readers, tried on recorded runs below. The runs are
launched by the coordinator from the main tree at `achesso`'s HEAD as it stands then.
**Amended the same day to DEC-369's rulings and to S349's `rating.sh` (`5a3bfe4`):** the
coordinator's sentence in the script is filled from DEC-369, and the three per-launch pins
(`head`, `bench`, `cand_sha256`) live in an untracked pins file, so they never dirty the tree
(below).

### What is played, and in which order

| run | what | games | control | hours (measured rates) | ceiling |
|---|---|---|---|---|---|
| gauntlet | `rating.sh` rated, S152's form, S264's seven anchors, 334 rounds a pairing | 4676 | 10+0.2, Hash 128, `8moves_v3.pgn` | 3 h 28 m to 3 h 36 m at 1349 to 1299 an hour; up to 3 h 50 m under `powersave` | 28800 s |
| drift | HEAD against `1680439`, S199's form | 2000 | 8+0.08, Hash 16, `noob_3moves.epd` | 57 m at 2110 an hour (the 2026-11-01 row: 52 m 56 s) | 7200 s |
| ltc | the drift's pair, DEC-202's form | 2000 | 32+0.32, Hash 64, `noob_3moves.epd` | 3 h 40 m to 3 h 45 m at 534 to 545 an hour; up to 4 h 00 m under `powersave` | 27360 s |

About 8 h 05 m to 8 h 50 m of play, 8.5 h with the checks between; each run is under four
hours, so each starts when ready (DEC-155). The throughputs at 10+0.2 and 32+0.32 were read
under `performance` or an unrecorded governor; the governor reads `powersave` today and the
harness's 8+0.08 rate read 7 % lower under it (2110 against 2277), which is the upper end of
each range. Fixed rounds, no bounds: DEC-143's worst case is the games themselves.

**Order: gauntlet, drift, ltc** -- the coordinator's, and the record gives no reason against it
and two for it. The gauntlet is the reading the plan turns on and it is the one run that cannot
be resumed (below), so it goes first; the 32+0.32 reading is read by no outcome and is the one
run that can be resumed, so it goes last, where a shutdown is likeliest to fall. **The owner has
not confirmed a four-hour window: the gauntlet starts at night on the coordinator's judgement,
and a stop voids it** (it restarts from zero). No run waits on another's result and none is
skipped on one.

### The outcomes, before a game (DEC-366 (3), its arithmetic verbatim)

- **G**, the drift point's Elo point estimate, HEAD against `1680439` (accepts (2), (3)).
  **G >= 232 continues the order; G < 232 stops it**: S126 does not start until the coordinator
  has put to the owner the shortfall in self-play Elo, the reserve candidates with their
  evidence and price, and a recommendation, and the owner has ruled; the network's timing is
  not among the options (DEC-179). 232 does not move (DEC-258).
- **R**, the gauntlet's anchor mean, and **h**, its 95 % half-width (next section). Then by
  the gauntlet:
  - **(a) R >= 3000**: the mark is read at the standing control. The coordinator puts the
    phase question to the owner with S343's costed proposal (DEC-179 keeps the un-parking the
    owner's); S102's screen, S266 and S133 move to the reserve; S126 runs meanwhile.
  - **(b) 3000 - h <= R < 3000**: not read as met. S126, then S127, then the gauntlet again,
    which is S152's; S102's screen, S266 and S133 wait on that second reading.
  - **(c) R < 3000 - h**: short. S126 and S127 run first, then S102's screen, S266 and S133 in
    the written order, each against the refit's constants.
- DEC-366 (3) puts the gate first ("Then by the gauntlet") and did not say what (a) to (c)
  do when G < 232. **DEC-369 (3):** (a) to (c) apply when G >= 232; G < 232 stops the order
  whatever R reads, and R goes to the owner with the shortfall.
- The 32+0.32 reading enters no outcome (accepts (4), DEC-202 (3)): recorded beside G with
  the ratio of its nElo to the drift point's, for S152's second control and DEC-368.

### How R and h are read -- `rating.sh` computes neither

Read from `rating.sh` at `d10092f`: it plays one gauntlet, then for each anchor runs `ordo -a
<list rating> -A <anchor> -s 1000 -F 95 -W -D` over the whole PGN and prints chesso's line from
that solve (`anchored on ...`). **It prints no anchor mean and no interval on one.** S240's
2765.7 was the five lines averaged by hand. ordo's +/- beside each line (23 to 36 at S240) is a
95 % margin with that anchor held fixed: one anchor's interval, without the list's error on the
anchor or anything about the others. `specs.md`'s "no narrower than about +/-60" is a floor the
2026-09-10 audit stated (Part B: anchor-choice SD 52.9 over S088's five solves, the list's
+/-11 to +/-18, the openings, the adjudication), never a computation. So **DEC-366's "95 %
half-width h" does not exist in the tree, and "3000 - h" means nothing until h is defined.**

R is defined as before: the plain mean of the seven solves (S240's form; DEC-258 (1)'s bar).
For h, three candidates, all printed by the reader:

| h | formula | on S240's five | what it implies for (b) and (c) |
|---|---|---|---|
| **h_t (DEC-369 (1))** | t(0.975, n-1) x s / sqrt(n), s the SD of the n solves; at seven, 2.4469 x s / 2.6458 | 47.38 | the mean's 95 % half-width with the anchor as the sampling unit: carries the anchor-choice dispersion, the term the audit named largest, with each solve's game noise and list error inside it. Treats DEC-077's compression, which is systematic, as scatter, so it describes the anchors' disagreement rather than locating the truth |
| h_stat | sqrt(sum ordo95^2 + sum list^2) / n | 13.71 | the games' and the list's errors alone, anchors independent. No anchor-choice term: an engine truly at 3000, which F08's arithmetic reads as 2964 to 2981 on this manifest, would land in (c) |
| 60 | `specs.md`'s floor | 60 | a constant for one solve, not for a mean of seven; (b) becomes 2940 to 3000 whatever the run shows |

**DEC-369 (1): h = h_t**, ruled before a game: the only one of the three that is a 95 %
half-width of the mean, which is what DEC-366 wrote, computed from the run rather than assumed.
The reader marks h_t as the h and prints the other two beside it, each with its outcome, so
nothing about the choice is hidden afterwards; they decide nothing. DEC-369's consequence:
with seven anchors and S240's spread h would be near 35.

Beside R and h, qualifying the reading and never moving DEC-258 (1)'s bar (DEC-366 (2), F08):
the per-anchor line (list rating and error, games, chesso's score, solve, ordo's 95 %, distance
from R), the OLS line of solve on list rating with its value at 3000 and that value's 95 %
(t at n - 2), 1 - slope (DEC-077's compression in slope form: S088 0.853 from its endpoints,
S240 0.886 by the fit), and the mean over the anchors within 200 of 3000 -- Leorik 2.4, Weiss
1.1 and Stash v30.0 on every list read so far.

### The list's ratings

`rating.sh` reads the anchors' ratings at run time through `tools/ccrl_rating.py`, from
`https://computerchess.org.uk/ccrl/404/rating_list_all.html` (a 302 to `/404/...`), into
`$OUT/ccrl_list.html`; a cache that exists is read and nothing is fetched. It fetches **after
the games**, so a site that does not answer fails the run at its end (`RATING-RUN-FAILED: an
anchor is not on the CCRL list`), the PGN kept. **And `tools/ccrl_rating.py` `fetch` sends
`User-Agent: chesso-S087`, which names this project to an outside site.** The script therefore
fetches the page itself before the first game, with curl's own client string, into
rating.sh's cache path; the run then sends nothing, and a fetch that fails, or a page without
all seven names, refuses the run before a game (DEC-369 (2)). S355, filed by DEC-369 as
filler (DEC-171: it moves no figure), gives the tool a generic client string and makes
`rating.sh` fetch first; until it lands, the script's fetch stands in.

Cached copies on 2026-12-01: S240's run 2 directory, `.tuning/rating_S240r2_20260927_093311/`
(list computed 2026-09-26, fetched 2026-09-27); S264's copy lived in a worktree that is gone.
Fetched 2026-12-01 by this preparation (curl's client string, six times, by hand and by the
checks and stub runs): the list **computed 2026-11-28**, every anchor present:

| anchor | 2026-10-12 (S264) | 2026-11-28 list |
|---|---|---|
| Blunder 7.1.0 | 2389 | 2388 |
| Leorik 2.1 | 2568 | 2567 |
| Blunder 8.5.5 | 2663 | 2662 |
| Stash 21.0 | 2714 | 2713 |
| Leorik 2.4 | 2830 | 2829 |
| Weiss 1.1 | 2987 | 2987 |
| Stash 30.0 | 3153 | 3153 |

**What DEC-366 (1) pins.** "The manifest pinned as `adocs/data/S264_anchors.md` holds it
today" pins the seven engines -- `references.tsv`'s rows, binaries, md5s -- which is what this
project has always called the manifest, and the manifest never held ratings: every rated run
read them on the day (S087, S088, S240; `rating.sh`'s "never hardcoded"). **DEC-369 (2): solve
with the list as it stands on the day, record its "Computed on" date, and print the 2026-10-12
ratings beside as a re-read of the same games** (`S267_anchor_ratings_2026-10-12.tsv`,
`--ratings`; exact, since a solve is the anchor's rating plus a difference ordo fixed from the
games). The difference today moves R by -0.71 (five anchors one lower); at S240's five the same
re-read moved R by +0.60. Pinning the 2026-10-12 ratings instead would make R a figure on a list
that no longer exists; the claim (DEC-258 (1)) is on the list.

### What is and is not a rating -- the conflict with accepts (6), settled by DEC-369 (6)

Accepts (6): "nothing here is a rating (DEC-108): no figure from it enters `adocs/specs.md`'s
measured strength". It was written on 2026-10-08 for a drift match and a 32+0.32 reading, both
self-play against an earlier chesso, for which it is right. DEC-360 and DEC-366 added a
gauntlet in S152's form -- `rating.sh` rated, S240's instrument -- and DEC-366 counts it as one
of DEC-108's three readings. **Read literally, (6) keeps the newest measurement on the CCRL
scale out of `specs.md`, whose measured-strength paragraph would then go on stating S240's 2766
as the current figure beside a newer one in the record** -- `specs.md` holds current state
only. This preparation proposed the wording below; **DEC-369 (6) took its substance and
amended (6)** (the amendment section above has the ruled wording):

> (6) the drift point and the 32+0.32 reading are not ratings (DEC-108): no figure from them
> enters `adocs/specs.md`'s measured strength. The gauntlet is a measurement on the CCRL Blitz
> scale by S240's instrument: its anchor mean R, with h, the spread and the per-anchor solves,
> enters the measured-strength paragraph as the newest measurement, dated, S240's kept as
> history, worded as a reading at 10+0.2 and expressly not the 3000 claim, which is S152's
> (DEC-258 (1), DEC-366).

So `specs.md` stays current and `touches:` gains `adocs/specs.md`; the wording names the risk,
a reader taking an R >= 3000 for the claim. **Never in `specs.md`:** G, the 32+0.32 figure, the
fitted line's value at 3000, the near-mark mean, h_stat, any self-play to list conversion
(2766 + 0.83 x G and the like), and any sentence that the mark is met.

### The other places the record left open, and what settled them

- **`excludes:` still reads "any rating run, which is S152's"**, and accepts (3)'s order clause
  is replaced by DEC-366 (1): both are S344's to amend (the pointer above). The run proceeds on
  DEC-366, which is newer.
- **The 32+0.32 reading's pair.** Accepts (4) says "beside it" and names no pair; S261 played
  its SPRT's pair, and here there is none. **DEC-369 (4): the drift's own pair, HEAD against
  `1680439`**, so the two runs play the same two engines at two controls (S151's and S261's
  form) and their ratio is the transfer of the whole span S240's rating stands at. (The
  alternative, HEAD against `e9d91e3`, would have isolated the evaluation block and compared
  with nothing at 8+0.08.)
- **DEC-362 is written for an SPRT. DEC-369 (5)** extends its five conditions to the
  fixed-games 32+0.32 run; the gauntlet and the drift point restart from zero (below).
- **`touches:` gains `tests/CMakeLists.txt`** (the reader's self-test, `test_s267_gauntlet_reading`,
  fast label, in the precedent of `test_s198_pairs` and `test_s105_pairs`), and
  `adocs/specs.md` (DEC-369 (6)).
- **No A/A is owed** if nothing moved: the last fixed-rounds A/A (2026-11-12, `7214ce5` against
  itself) ran under kernel 7.2.15-76070215-generic and fastchess `alpha 1.8.1
  20260720-daa3ea2` on `noob_3moves.epd`, all three still so on 2026-12-01; S349 changes only
  the candidate's name on rating.sh's command line (its accepts (5)). The script refuses if the
  kernel, fastchess or a book has moved.

### The candidate, the reference and the anchors, as found on 2026-12-01

- **The main tree's `build/src/chesso` was stale** on 2026-12-01 01:20: it answered `id name
  Chesso 2e25582-dirty native` (built 2026-11-13 12:09). It is rebuilt clean at HEAD before the
  gauntlet; both the script and S349's `rating.sh` refuse it otherwise.
- **Identity, two checks.** S349 (`5a3bfe4`) makes `rating.sh` ask its snapshot for `id name`
  before a game and refuse a sha that is not HEAD's, a bare or short stamp, the tune build, and
  a `-dirty` that disagrees with `git diff --quiet HEAD` either way; the PGN, ordo's tables and
  the report then name the side `chesso-<sha>`. **A clean build on a tree with any tracked edit
  is refused**, so the tracked tree must be HEAD's at launch. The script keeps its own check
  before that one, because the sha256 pin is stronger: it refuses unless `build/src/chesso`
  answers `Chesso <head> native` (no `-dirty`, no `tune`), is no older than any source, benches
  the pin and hashes to the pin, and unless `git diff --quiet HEAD` is clean. The `banner`
  stage then checks the snapshot rating.sh plays (the newest `/tmp/chesso-rated.*`) against
  the same sha256, the banner's `candidate   Chesso <head> native` and `pgn name
  chesso-<head>` lines, and that no `diff` or tracked `uncommitted at launch` line stands; the
  reader refuses a `-dirty` or `-tune` name and, under `--head`, any other sha. A clean build of
  one commit is the same bytes wherever it is built -- measured: `d10092f` built in three
  directories, `f6d6d44b...` each time; `5a3bfe4` in two (`build/` and a `.ref-builds/`
  worktree), `a713afd7...` both, bench 4707943; `1680439` in three, `cb95391b...` each -- so
  `cand_sha256` is also what the drift stage builds into `.ref-builds/<head>`. There
  `fastchess.sh`'s own check has the holes S356 closes, and the sha256 pins on both sides stand
  in for it.
- **The pins file.** The build stamp carries HEAD's short sha, so `head` and `cand_sha256` are
  known only after the last commit and the clean build, and a tracked edit of the script to
  hold them would dirty the tree S349's check reads. They live in
  `/home/max/ws/chesso/.tuning/coord/S267/pins.env` (gitignored, untracked), which the
  coordinator writes; the script reads it as text, never sources it, and refuses a missing file,
  another key, a key twice or not at all, a malformed value, and a value that disagrees with
  what it finds. Each stage prints the pins and the file's sha256 and copies it into its
  `$OUT`; `banner` refuses an `$OUT` copy that is not the file; the record commits it as
  `adocs/data/S267_pins.txt`. The format, three `key=value` lines, `#` lines ignored:

  ```
  # S267 pins, written after the last commit and the clean build
  head=5a3bfe4
  bench=4707943
  cand_sha256=a713afd7c39dcfa05381c936c2aaa45dc1749cd3be1df672268fb9eec93c6884
  ```

  (that example is `5a3bfe4`'s, built clean on 2026-12-01; the real one is HEAD's at launch).
- **The reference `1680439`**: builds under today's gcc 13.3, `bench` 4803214 (S240's record's
  figure), `id name Chesso 1680439 native`, sha256
  `cb95391b82372ddc44c53bd46762f79434f6608c52363c603709442c940eb3bc`, padding off (before
  S273), as in both earlier rows. **Absent from the main tree's `.ref-builds/`** (only
  `7214ce5` is there). The drift stage builds it and HEAD with `fastchess.sh` `build_ref`'s own
  commands before the run and checks both against their pins: `fastchess.sh` then finds them
  cached, and its load guard -- read straight after it builds -- does not report the build's
  own load, as S261's drift point did (`WARNING: ... 3.10`).
- **The seven anchors, all present after the 18 days and the reboot**: each binary
  executable, its md5 the manifest's, and each answers its manifest `id name` -- Blunder 7.1.0
  (`294d3252...`), Leorik 2.1 (`83006129...`), Blunder 8.5.5 (`e354234b...`), Stash v21.0
  (`5117fbc2...`), Leorik 2.4 (`8e53f890...`), Weiss 1.1 (`a7868b74...`), Stash v30.0
  (`36cc2833...`), all under `/home/max/ws/engines/`. The script re-checks every one.
- Machine on 2026-12-01: kernel 7.2.15-76070215-generic, fastchess alpha 1.8.1
  20260720-daa3ea2, ordo 1.2.6, 12 cores, governor `powersave` (read, not set);
  `noob_3moves.epd` sha256 `2011193b...`, `8moves_v3.pgn` `5835239f...`.

### The abort rule, every run

Void, and nothing read: (1) a crash, disconnect, stall or illegal move -- the harness voids
itself; (2) time forfeits over 1.0 % of an engine's own games -- `rating.sh` voids itself
(DEC-075), and for drift and ltc `tools/forfeit_report.py --max-pct 1.0` over the PGN, either
side (S101's, DEC-202 (4)'s); (3) a banner that is not the pin -- `S267_reading.sh banner`
prints `S267-BANNER-MISMATCH`, the run is stopped at once and relaunched when the cause is fixed;
(4) another load -- a build, a suite, a fit, a second match or any CPU-bound process of another
session seen while the run plays, the watcher's load log the record of it; for drift and ltc
DEC-363's bins are read before the figure is written (`S267_bins.py`: `VOID` for a dip that is
asymmetric or holds a forfeit, a symmetric one recorded); the gauntlet's PGN carries no node
counts, so a load seen there voids it; (5) power lost, a hang, a reboot the owner did not
command (DEC-362's consequence); (6) the watcher's ceiling; (7) the owner's stop, as below.
Nothing else stops a run, and none is stopped on its figures.

### Stops and resumes (DEC-362; fastchess `daa3ea2`'s source read, no resume tried with games)

`rating.sh` drives one fastchess invocation for the whole gauntlet; `fastchess.sh` one per
match. Neither passes `-config outname=`, so fastchess writes `config.json` (every 20 games and
at exit) into its working directory; the script starts each run from its own `$OUT`, so each
run's state lands beside its PGN. Both harnesses snapshot the candidate into `/tmp` and their
`EXIT` traps delete it; `/tmp` does not survive a boot.

- **Gauntlet: restarts from zero.** fastchess 1.8.1 drops the saved statistics of a tournament
  of more than two engines when it loads `config.json` ("Warning: Stats will be dropped for more
  than 2 engines", `app/src/cli/cli.cpp` `parseConfig`), and its scheduler restarts its round
  counter at games played over games per pairing (`TournamentSchedulerBase`), a two-engine
  count; with `pgnout` appending, a resume would play a fresh 4676-game gauntlet into the same
  PGN, which rating.sh's tail never reads anyway (a hand resume runs fastchess alone). Stop:
  find fastchess by its working directory, `for p in $(pgrep -x fastchess); do [ "$(readlink
  /proc/$p/cwd)" = "<OUT>" ] && kill -INT "$p"; done`; rating.sh prints `RATING-RUN-FAILED`.
  The partial run is archived with the record and never read (S240's run 1's precedent).
  Cost: the hours played, at most 3 h 50 m. **The owner has not confirmed a four-hour window:
  the gauntlet starts at night on the coordinator's judgement, and a stop voids it** (DEC-369
  (5)).
- **Drift: restarts from zero.** At most about an hour lost, cheaper than a two-segment
  reading `S199_drift.py` does not take. Stopped as above (`SPRT-RUN-FAILED` from the
  harness's trap).
- **32+0.32: resumed under DEC-362's five conditions, extended to it by DEC-369 (5).**
  Two engines, so fastchess keeps the statistics and its counters are right (as S124's parts
  A and B, resumed twice). The procedure, written before any stop:
  1. Find fastchess as above (`fc`). Read the candidate's snapshot path from its command line,
     `tr '\0' '\n' < /proc/$fc/cmdline | sed -n 's/^cmd=\(\/tmp\/chesso-candidate\..*\)/\1/p'`,
     and copy it, with `-p`, into `.tuning/coord/S267/ltc_resume/`; its sha256 must be
     `cand_sha256`.
  2. `kill -INT $fc` and wait for it to exit; fastchess saves `config.json`, fastchess.sh's trap
     prints `SPRT-RUN-FAILED` and the watcher ends.
  3. Copy `<OUT>/config.json`, `<OUT>/fastchess.log` and the console into the same directory,
     with a `SHA256SUMS`; note `games.pgn`'s game count and sha256. DEC-362 (3): the saved
     wins + losses + draws equal twice the saved pairs, or differ by the games in flight.
  4. After the boot, DEC-362 (2): `uname -r`, `fastchess --version`, the book's sha256 as
     pinned; `.ref-builds/1680439/build/src/chesso` is `ref_sha256`; restore the snapshot to its
     own `/tmp` path with `cp -p` and check it is `cand_sha256`; `sha256sum -c` in the resume
     directory, and `cmp` of `<OUT>/config.json` with the saved copy. Anything moved: void,
     restart from zero (and a kernel move owes the A/A first).
  5. Nothing else on the machine; `.tuning/coord/NO_COMPILE` in place; then, on its own command
     line, `cd <OUT>` and
     `nohup setsid -w nice -n 10 bash -c 'fastchess -config file=config.json; rc=$?;
     python3 /home/max/ws/chesso/tools/forfeit_report.py --max-pct 1.0 games.pgn; echo
     "SPRT-RUN-$([ $rc -eq 0 ] && echo DONE || echo FAILED) rc=$rc"' >
     /home/max/ws/chesso/.tuning/s267_ltc_resume1.console 2>&1 & echo $!`
  6. The first report continues the saved count with the same two names; the watcher is armed
     on the new console with the ceiling less the hours played.
  7. At the end, by hand since fastchess.sh's tail did not run: the termination census (only
     normal, adjudication and time forfeit), the forfeit census, DEC-362 (4) in
     `S124_partB_segments.py`'s form with this run's segment dates (segments' Elo within 2.58
     standard errors of their difference; each side's nodes per second within 3 % between
     them), `S267_bins.py` over the whole PGN, and DEC-362 (5)'s record: both segments, the
     stop's time and reason, the saved state's digest.

### Launch, watchers, and the checklist

Each launch on its own command line, from `/home/max/ws/chesso`, the PID from `$!`:

```
nohup setsid -w nice -n 10 adocs/data/S267_reading.sh gauntlet > .tuning/s267_gauntlet.console 2>&1 & echo $!
nohup setsid -w nice -n 10 adocs/data/S267_reading.sh drift > .tuning/s267_drift.console 2>&1 & echo $!
nohup setsid -w nice -n 10 adocs/data/S267_reading.sh ltc > .tuning/s267_ltc.console 2>&1 & echo $!
```

The watcher, one per run, armed through `Monitor` with `persistent: true` (four exits: either
marker, the process gone, the ceiling; the load logged each minute for the abort rule):

```
bash -c '
  end=$(($(date +%s)+CEILING))
  until grep -qE "MARKERS" "$1"; do
    if ! kill -0 "$2" 2>/dev/null; then grep -qE "MARKERS" "$1" && exit 0; exit 3; fi
    [ "$(date +%s)" -ge "$end" ] && exit 124
    echo "$(date +%FT%T) $(cut -d" " -f1-3 /proc/loadavg)" >> "$3"
    sleep 60
  done' _ /home/max/ws/chesso/.tuning/s267_RUN.console PID /home/max/ws/chesso/.tuning/s267_RUN.load
```

with RUN, CEILING and MARKERS: `gauntlet`, 28800, `RATING-RUN-(DONE|FAILED)`; `drift`, 7200,
`SPRT-RUN-(DONE|FAILED)`; `ltc`, 27360, `SPRT-RUN-(DONE|FAILED)`. The script's own refusals print
the same markers, so a refused launch ends its watcher at once. The load log reads about 12
while a match plays; a stretch well above that is the abort rule's (4) to look at.

**From the last commit to the gauntlet launched**, in `/home/max/ws/chesso`, in order:

1. The last commit has landed (this preparation, and S102's phase 1 if it goes first);
   `git status --short` shows no tracked change -- untracked `??` lines are allowed, a ` M` or
   `M ` line is not (S349 refuses a clean build beside it).
2. `test -e .tuning/coord/NO_COMPILE && echo STOP` prints nothing; `cmake --build build -j12`.
3. `printf 'uci\nquit\n' | build/src/chesso | grep '^id name'` reads `id name Chesso <HEAD>
   native`, `<HEAD>` being `git rev-parse --short HEAD`.
4. `build/src/chesso bench 2>/dev/null | tail -1` reads `4707943 nodes ...`; anything else
   stops here: something functional landed.
5. Write the pins, the bench as the record expects it and not as the binary printed it:
   `mkdir -p .tuning/coord/S267 && printf '# S267 pins, written after the last commit and the
   clean build\nhead=%s\nbench=4707943\ncand_sha256=%s\n' "$(git rev-parse --short HEAD)"
   "$(sha256sum build/src/chesso | cut -d' ' -f1)" > .tuning/coord/S267/pins.env`, then `cat` it.
6. `adocs/data/S267_reading.sh check gauntlet` ends `S267-CHECK-OK gauntlet`, having fetched
   the list once and printed the seven ratings and its "Computed on" date.
7. `touch .tuning/coord/NO_COMPILE`; `cat /proc/loadavg` and `ps aux --sort=-%cpu | head` show
   nothing of another session's on the CPU.
8. On its own command line: `nohup setsid -w nice -n 10 adocs/data/S267_reading.sh gauntlet >
   .tuning/s267_gauntlet.console 2>&1 & echo $!` -- the PID.
9. `OUT=$(sed -n 's/^cwd         \([^ ]*\) .*/\1/p' .tuning/s267_gauntlet.console)` once that
   line is there (after the probes and the list fetch; the script then waits up to ten minutes
   for the load).
10. Once `$OUT/console.txt` has `Started game 1 of 4676`: `adocs/data/S267_reading.sh banner
    gauntlet "$OUT" .tuning/s267_gauntlet.console` ends `S267-BANNER-OK gauntlet <OUT> head
    <HEAD>`; anything else, stop the run (abort rule (3)).
11. Arm the watcher: `gauntlet`, 28800, `RATING-RUN-(DONE|FAILED)`, the PID.

**No commit from the gauntlet's launch to the end of the last run (DEC-369 (7))**: every stage
refuses a HEAD that is not `head`, and a commit would move the build stamp and `cand_sha256`
with it. Status edits stay uncommitted until the record; a tracked edit after the gauntlet's
launch does not touch the drift or 32+0.32 runs, which play commits (`CAND`).

**For each run:** launch; read its OUT from the console's `cwd` line; within two minutes
`adocs/data/S267_reading.sh banner <run> <OUT> .tuning/s267_<run>.console` prints
`S267-BANNER-OK` (else stop it: abort rule (3)); arm the watcher.

**Between runs:** the console's marker read -- `RATING-RUN-DONE rated OK` or `SPRT-RUN-DONE`,
no `-INVALID`; the forfeit census within 1.0 % (rating.sh prints it; for drift and ltc
`python3 tools/forfeit_report.py --max-pct 1.0 <OUT>/games.pgn` exits 0); for drift and ltc
`python3 -I adocs/data/S267_bins.py <OUT>/games.pgn` ends `STANDS`; the load log has no stretch
above the match's own; `cat /proc/loadavg` and `ps aux --sort=-%cpu | head` show nothing else
(the script itself waits up to ten minutes for the one-minute load to fall to 3.00, and refuses
after); then `check` and launch the next. **After the last**: `NO_COMPILE` removed, the record.

### DEC-171 findings open on the day, none reached by these runs

`2026-12-01_adversarial` F01 and F03 (S348, the SAN parser, read only by `pgn_to_positions` and
`make_book`; fastchess reads both books itself), F04 (S350, the gate), F05 (S351, a `position`
with an unknown base; fastchess sends `startpos` or `fen`), F06 (S352, datagen's label at the
hundredth halfmove), F07 (S353, a fullmove number over 65535; no book position has one), F08
(S354, tab-separated UCI tokens; fastchess sends spaces). F02 was S349, landed in `5a3bfe4`.
Filed by DEC-369 as filler: S355 (the list's client string and fetch-first; the script fetches
first meanwhile) and S356 (`fastchess.sh`'s identity check; the drift stage's sha256 pins on
both sides stand in). The Open list on the day: S102, S267, S126, S127, S343, S344, S347,
S345, S346, S348, S352, S350, S351, S354, S353, S355, S356.

### The record

- `adocs/data/S267_gauntlet_reading.txt`: `python3 -I adocs/data/S267_gauntlet_reading.py
  <OUT> --head <head> --ratings adocs/data/S267_anchor_ratings_2026-10-12.tsv --console
  .tuning/s267_gauntlet.console`, with the command at its head; `specs.md`'s measured strength
  takes R, h, the spread and the per-anchor line as a dated reading that is not the claim
  (DEC-369 (6)).
- `adocs/data/S267_gauntlet_report.txt` (rating.sh's `report.txt`, already through
  `tools/trim_console.py`; S240's trimmed to 0.6 MB, so well under the gate's 20 MB),
  `S267_gauntlet_anchors.tsv`, `S267_gauntlet_forfeits.txt`, `S267_gauntlet_preflight.txt`
  (the list's md5 and date, the anchors' md5s, the candidate's sha256).
- The drift row: `python3 -I adocs/data/S199_drift.py <OUT> .tuning/s267_drift.console --tsv
  adocs/data/S267_drift.tsv --verdicts S101,S122 --conversions none` (since `8ffce9b`, the
  only commits with a new `Bench:` are `bc550ea`, S101, and `1ffc96e`, S122; every other
  `src/` commit is `No functional change`); its console through `tools/trim_console.py
  --summary` as `adocs/data/S267_drift.log`. Tried: the reader takes the script's preflight
  lines ahead of the banner (S118's log with them prepended, `--dry-run`, read as before).
- `adocs/data/S267_ltc.log`, the same way; `adocs/data/S267_bins.txt`, both bins readings.
- `adocs/data/S267_pins.txt`, the pins file as the runs read it (its sha256 is in each run's
  `preflight.txt` and the `banner` output).
- The archive (DEC-235): one `chesso_S267_reading_<date>.tar.xz` with a bare-name `.sha256`,
  holding the three run directories (console.txt, games.pgn, fastchess.log, config.json, the
  list page, ordo's outputs, preflight.txt, build logs), the three consoles and load logs, and
  any void run's; built under `.tuning/`, `xz -t` and `sha256sum -c` there, then moved in.
- No DEC-220 block: none of the three is an SPRT. What `tools/gate.sh --message` checks on
  the record commit: the suite in both builds, the 20 MB rule on every added file, and no
  `Bench:` line owed, the commit touching no `src/`.

Commit message, shape only:

```
Record S267's reading: G <x> against 232, R <y> on seven anchors

The drift point, HEAD <sha> against 1680439 at 8+0.08, Hash 16: Elo <x> +/- <x95>,
nElo <n> +/- <n95>, 2000 games -- the gate <continues|stops> (232). The gauntlet in
S152's form, 10+0.2, Hash 128, 4676 games on S264's seven anchors, the list computed
<date>: anchor mean R <y>, h_t <h> -- DEC-366 (3) (<a|b|c>). Beside it, not moving
the bar: the fitted line <f> +/- <f95> at 3000, the mean <m> over Leorik 2.4,
Weiss 1.1 and Stash v30.0. The 32+0.32 reading on the drift's pair: nElo <l> +/- 15.2,
<ratio> of the 8+0.08 figure, an estimate (DEC-202). No SPRT. A reading, not the
claim, which stays S152's (DEC-366). Forfeits <...>; DEC-363's bins STANDS. Runs in
the owner's archive, chesso_S267_reading_<date>.tar.xz (DEC-235).
```

### The readers, tried on recorded runs before this one

`S267_gauntlet_reading.py` on S240's run 2 directory (`.tuning/rating_S240r2_20260927_093311/`,
ordo tables and PGN cross-checked, both agree): per anchor 2762.0 / 2702.6 / 2794.2 / 2773.1 /
2796.7 with scores 89.4 / 68.3 / 68.0 / 58.5 / 45.3 %, **R 2765.72 and spread 94.1, the
record's**; SD 38.16, **h_t 47.38**, h_stat 13.71; fitted line 2466.61 + 0.1136 x list,
**2807.5 +/- 145.5 at 3000** (five anchors, all below 2850, t at 3), 1 - slope 0.886; within
200 of 3000 only Leorik 2.4, 2796.70; the list computed September 26, 2026. With the
2026-10-12 ratings: R 2766.32 (+0.60). **The same directory with chesso renamed
`chesso-1680439` in the report, ordo's tables and the PGN, read with `--head 1680439`: every
figure the same**, the candidate line `chesso-1680439`; the recorded directory under
`--head 1680439` is refused (the legacy name). Its `--self-test` (33 cases: the record's
figures; S349's names, `-dirty`, `-tune`, two names, a wrong head and the legacy name under
`--head`; the re-read; a fabricated run directory; four refusals) is
`test_s267_gauntlet_reading`.
`S267_bins.py` on the 2026-11-01 drift point (6 bins) and S261's 32+0.32 reading (24 bins):
both `STANDS`, no `LOW`, no `RATIO`. `S267_reading.sh`: `check` passes all three stages on the
preparing worktree with its pins filled for `d10092f`; each stage run in full against a stub
`fastchess` on `PATH` (no game played) reaches fastchess with the pinned command line --
`-rounds 1000`, no `-sprt`, `tc=8+0.08 option.Hash=16` and `tc=32+0.32 option.Hash=64`; the
gauntlet's `-tournament gauntlet -seeds 1 -rounds 334 -games 2`, `tc=10+0.2 option.Hash=128`
-- from its own `$OUT`, the drift stage having built `.ref-builds/d10092f` to the pinned bytes
and `fastchess.sh` taking both sides from the cache; `banner` passes on those consoles and
refuses a changed hash line, a wrong candidate and a changed snapshot; the unfilled script
refuses, and so does a `TC` in the environment. **Re-run after S349 and DEC-369**, in a clean
scratch worktree at `5a3bfe4` with this preparation's four files untracked beside it -- the
coordinator's situation at launch -- and a pins file for `5a3bfe4`'s clean build
(`a713afd7...`): `check gauntlet` passes; the gauntlet stage against the new `rating.sh` and a
stub fastchess reaches fastchess with `name=chesso-5a3bfe4`, the banner reading `candidate
Chesso 5a3bfe4 native`, `pgn name    chesso-5a3bfe4`, `uncommitted at launch: 0 tracked file(s)
differ from HEAD, 4 untracked`; `banner` passes on that live run (the snapshot's sha256 the
pin) and refuses a `-dirty` name and a `diff` line; the drift stage built `.ref-builds/5a3bfe4`
to `a713afd7...` and `.ref-builds/1680439` to `cb95391b...`, waited 75 s for the load its
builds raised, and `fastchess.sh` took both from the cache; the 32+0.32 stage passed; the pins
file is refused missing, malformed, with a key twice, with an unknown key, with a key missing,
with another head, another sha256 and another bench; a tracked edit is refused before
`rating.sh` would refuse it.

### What the coordinator writes before launch

Only the pins file, steps 1 to 5 above. The coordinator's sentence and the rulings are in the
committed script, filled from DEC-369 on 2026-12-01; no bracketed marker stands in it, and the
script still refuses one if it ever does.

## The reading, 2026-12-01

Recorded by the record's implementing agent (Opus 5.5, briefed by the coordinator) in two
phases. Phase 1 ran while the 32+0.32 run still played: nothing compiled, no engine started, no
network, every reader under `nice -n 19`. **One load is owed a name:** the hand solve of the
second gauntlet ran `ordo` six times with `-n 12` from 10:25:21 to 10:25:29, about eight
seconds on twelve threads inside the 32+0.32 run's ninth minute (the file times under
`.tuning/coord/S267/record/solve_six/`; found by the fast check). Phase 2 ran after it ended
(13:44:48): the 32+0.32 figures, the archive and the suite.

### What was played, in order

All four at HEAD `81db9a3`, bench 4707943, the candidate `c7bee348...`, the pins file sha256
`1756935e...` (`adocs/data/S267_pins.txt`, byte for byte; every run's `$OUT` copy the same).
The machine booted 2026-12-01 00:23:15 and did not reboot until the record.

| # | run | OUT under `.tuning/` | played | marker |
|---|---|---|---|---|
| 1 | gauntlet | `s267_gauntlet_20261201_025232` | 02:52:32 to 06:04, 4676 games | `RATING-RUN-INVALID`: void |
| 2 | drift | `s267_drift_20261201_060743` | 06:07:51 to 07:00:03, 2000 games, 52 m 14 s | `SPRT-RUN-DONE full` |
| 3 | gauntlet, from zero | `s267_gauntlet_20261201_070037` | 07:01:35 to 10:12:27, 4676 games, 3 h 10 m 55 s | `RATING-RUN-INVALID`: read under DEC-370 (2) |
| 4 | 32+0.32 | `s267_ltc_20261201_101615` | 10:16:15 to 13:44:48, 2000 games, 3 h 28 m 35 s | `SPRT-RUN-DONE full` |

### The first gauntlet: void, read nowhere

Stash v21.0 lost 9 of its 668 games on time, 1.35 % against DEC-075's 1.0 %; every other anchor
0 of 668, chesso 0 of 4676. Terminations 4056 adjudication, 611 normal, 9 time forfeit; 0 log
lines for a disconnect, stall, illegal move or crash. The abort rule (2): void, nothing read. No
solve of it exists and none was made. The record takes its forfeit census and preflight
(`S267_gauntlet_run1_VOID_forfeits.txt`, `_preflight.txt`) and its forfeits' signatures:
Stash's own last comment 0.00 at depth 79 to 255, the late move 0.37 to 5.93 s, overruns 10 to
3008 ms, rounds 690 to 2188, starts 03:49 to 05:51 (`S267_gauntlet_forfeit_signatures.txt`).
Its watcher kept no load log.

### The rule for the second gauntlet, fixed before its first game

The coordinator wrote `.tuning/coord/S267/gauntlet_rerun_prereg.md` at 06:09:39 (birth and
modify time), 51 minutes before the second run's first game, blind to any R; sha256
`96ef3e597ba5cfe03f4a81d5ad85a62064a4184bd96fd62ab0cd3efef96cd4fb`, committed byte for byte as
`adocs/data/S267_gauntlet_rerun_prereg.md`. It is DEC-370, proposed there and recorded by the
coordinator on the owner's delegation; the owner may still rule otherwise. Its (2): `rating.sh`
voids on the forfeit rate, Stash v21.0 is the only engine over 1.0 %, and no other clause of the
abort rule fires -> the reading is taken over the six other anchors, Stash v21.0's 668 games
removed from the PGN, the sweep solved by hand in `S088_solve.sh`'s form, R the mean of the six
solves, h = t(0.975, 5) s / sqrt(6).

### The second gauntlet: rule (2)'s conditions, checked on its files

- `forfeits.txt` and the PGN: Stash v21.0 10 of 668, 1.50 %, the only engine over 1.0 %; every
  other anchor 0 of 668; chesso 0 of 4676; `FORFEIT-RATE-EXCEEDED: Stash v21.0` alone.
- Terminations over the PGN's 4676 games: 4047 adjudication, 619 normal, 10 time forfeit; 0
  outside the three. 0 lines in `fastchess.log` for a disconnect, stall, illegal move or crash;
  fastchess's own `Player: Stash v21.0  Timeouts: 10  Crashed: 0`. The console's other warnings:
  `PV continues after` (threefold 35238, fifty-move 3634, the trimmed report's counts) and 22
  `Bestmove does not match beginning of last PV`, all from Stash v30.0; neither is a clause of
  the abort rule.
- The banner: the console reads `candidate   Chesso 81db9a3 native`, `pgn name    chesso-81db9a3`,
  no `diff` and no `uncommitted at launch` line; the preflight's candidate sha256 is the pin.
  `S267-BANNER-OK` itself is in the coordinator's notes, not in a file.
- The forfeits' signatures: nine of ten carry Stash's last comment 0.00 at depth 77 to 255, one
  (round 1985) -3.49 at depth 44; overruns 20 to 10322 ms. In round 1166 Stash sent no move at
  all: the `loses on time` comment sits on chesso's move, and Stash's last report is its move
  before (0.00 at depth 97, 0.453 s). Engine-reported numbers, quoted.
- The load (abort rule (4)), from `.tuning/s267_gauntlet2.load`, one reading a minute, 191
  minutes from 07:01:50 to 10:11:52: one-minute load median 13.64, p10 13.03, p90 14.48 (nearest
  rank and interpolated agree), max 15.50, min 12.60 after the first three minutes' ramp (5.12,
  10.89, 12.35). Thirty-minute blocks hold medians 13.45 to 13.73. The two highest minutes are
  near the end, 10:09:52 15.26 and 10:10:52 15.50; the five-minute figure there is 14.16, under
  the run's own 14.27 at 07:24 and 08:46, and the one-minute figure is back to 13.56 at 10:11:52.
  The drift's log,
  chesso's binaries alone, reads median 12.27, p10 12.09, p90 12.47, max 12.71. The gauntlet's
  level sits about 1.4 above it throughout, which the anchors' runtime threads would account for
  (the coordinator saw `blunder-7.1.0.bin` at 6 to 7 threads); the files name no other process.
  The coordinator's 10:14 check that left `blunder-7.1.0.bin` spinning came after the last game
  ended: its PID, 3829122, is 692 below the 32+0.32 wrapper's (3829814, 10:16:15), and the
  gauntlet used about 47 PIDs a second. The cause of the 10:09 to 10:10 rise is not in the files.
  Read as the gauntlet's own level; the abort rule (4) is not taken to fire.
- No stop, no power loss, no reboot: fastchess `Finished match`, the load log continuous.

All of (2)'s conditions hold. `adocs/data/S267_gauntlet_solve.sh` checks the forfeit,
termination and log conditions again before it solves, and refuses otherwise.

### The figures

**The drift point, G.** HEAD `81db9a3` against `1680439`, 8+0.08, Hash 16, `noob_3moves.epd`,
2000 games: Elo **+334.88 +/- 18.89**, nElo 472.45 +/- 15.23, W 1605 L 113 D 282, Ptnml
[2, 17, 113, 223, 645], pair variance 0.1505, 52 m 14 s. 0 forfeits on either side; terminations
1812 adjudication, 188 normal. `S267_bins.py`: 6 bins, cand/ref sd 0.25 % about +3.42 %, no
`LOW`, no `RATIO`, `S267-BINS: STANDS`. The load log as above. The row is the series' third:
+41.26 +/- 25.51 Elo over 2026-11-01's, with S101 and S122 landed since.

**The gauntlet, R and h, six anchors** (`adocs/data/S267_gauntlet_reading.txt`), the list
computed November 28, 2026, read from the run's saved page:

| anchor | list | games | chesso's score | solve | ordo95 |
|---|---|---|---|---|---|
| Blunder 7.1.0 | 2388 | 668 | 97.9 % | 3062.5 | 71.4 |
| Leorik 2.1 | 2567 | 668 | 92.8 % | 3016.1 | 38.2 |
| Blunder 8.5.5 | 2662 | 668 | 90.2 % | 3051.6 | 35.3 |
| Leorik 2.4 | 2829 | 668 | 79.9 % | 3071.0 | 27.8 |
| Weiss 1.1 | 2987 | 668 | 59.9 % | 3057.4 | 22.7 |
| Stash v30.0 | 3153 | 668 | 29.5 % | 2999.9 | 24.1 |

- **R 3043.08** over six; sd 28.38; **h_t 29.78** = t(0.975, 5) 2.5706 x 28.38 / sqrt(6), the h
  (DEC-369 (1)); spread 71.1. Beside it, deciding nothing: h_stat 17.57, the floor 60.
- The fitted line, beside and not moving the bar: solve = 3145.35 - 0.0370 x list, **3034.4
  +/- 45.4 at 3000** (t at 4), 1 - slope 1.037, residual sd 29.52.
- Within 200 of 3000: Leorik 2.4, Weiss 1.1, Stash v30.0, mean **3042.77**.
- Re-read on the 2026-10-12 ratings: R 3043.75 (+0.67), h_t 30.00.
- **Side reading, CONTAMINATED and NOT R**: the unfiltered PGN, all 4676 games with Stash
  v21.0's ten forfeits, solved on Stash v21.0 at 2713 as `rating.sh`'s sweep would have: 3057.1
  +/- 31.4; chesso scored 585.5 of 668 against it, 10 of those points from the forfeits.
- Removing the 668 games moved ordo's fitted white advantage and draw rate (17.75 and 31.03 %
  against 17.22 and 30.66 % unfiltered) and moved no solve by more than ordo's printed 0.1.

**The 32+0.32 reading** (`adocs/data/S267_ltc.log`), the drift's pair, HEAD `81db9a3` against
`1680439` (DEC-369 (4)), 32+0.32, Hash 64, `noob_3moves.epd`, 2000 games, an estimate and never a
verdict (DEC-202 (3)): Elo **+342.04 +/- 18.69**, nElo **+498.45 +/- 15.23**, W 1586 L 76 D 338,
Ptnml [2, 15, 95, 247, 641], 3 h 28 m 35 s (the pre-registration's estimate was 3 h 40 m to
4 h 00 m). 0 forfeits on either side (`S267_ltc_forfeits.txt`, exit 0); terminations 1769
adjudication, 231 normal; no `Incomplete mating PV` and no `PV continues after` block;
`fastchess.log` empty. `S267_bins.py`: 22 bins, cand/ref sd 0.59 % about +5.08 %, no `LOW`, no
`RATIO`, `S267-BINS: STANDS`; the last bin, 13:40, holds the 28 games that ended as the run wound
down, both sides up together (+13.54 and +12.43 %). The load log, 209 minutes from 10:16:31 to
13:44:33: median 12.11, p10 12.03, p90 12.27, max 12.99 (10:25:31), 30-minute block medians 12.08
to 12.18, the ramp at the start and the wind-down at the end the only readings outside 12.0 to
13.0. The maximum is the minute of the hand solve named above (12.21 before it, 12.99, then
12.63); the bin that holds it, 10:20, reads cand +0.26 % and ref -0.38 %, inside the run's own
scatter, and DEC-363's bins are what the abort rule's clause (4) is read by. Nothing in the
abort rule fires.

The ratio the pre-registration records, the 32+0.32 nElo over the 8+0.08 nElo: 498.45 / 472.45 =
**1.055 +/- 0.047** (95 %, by the delta method over the two independent intervals, each +/- 15.23;
Fieller's interval reads 1.009 to 1.103). In logistic Elo the same ratio is 342.04 / 334.88 =
1.021 +/- 0.080. The difference is +26.00 +/- 21.54 nElo. Recorded beside G for S152's second
control and DEC-368; it enters no outcome (accepts (4), DEC-202 (3)).

### The outcome, arithmetic only

G = 334.88 >= 232: the gate continues the order (DEC-369 (3): (a) to (c) apply). R = 3043.08
>= 3000, so by DEC-366 (3) the reading is **(a)**: "R >= 3000: the mark is read at the standing
control. The coordinator puts the phase question to the owner with S343's costed proposal
(DEC-179 keeps the un-parking the owner's); S102's screen, S266 and S133 move to the reserve;
S126 runs meanwhile." (3000 - h = 2970.22; R is above 3000 itself, so h does not enter.) R is a
six-anchor mean under DEC-370 (2), not the seven-anchor quantity DEC-366 names; what that means
for the phase question is the owner's. The 32+0.32 reading enters no outcome.

### Deviations from the pre-registration

- **The order became gauntlet, drift, gauntlet, 32+0.32**, not gauntlet, drift, 32+0.32: the
  first gauntlet was void and the second restarted from zero after the drift point, as DEC-369
  (5) and the abort rule have a void restart.
- **The first gauntlet's watcher kept no load log**; it is void and read nowhere either way.
- **The second gauntlet's console is `.tuning/s267_gauntlet2.console`**, not the
  pre-registered `.tuning/s267_gauntlet.console`, which keeps the first run's.
- **The reading is over six anchors** (DEC-370 (2)), not seven: R, h with t at 5,
  the fitted line with t at 4.
- **The reader ran on the hand solve's directory, not on `rating.sh`'s OUT**, and without
  `--console`: the run printed no `RATING-RUN-DONE rated OK`, and `rating.sh` wrote no
  `anchors.tsv` or ordo tables. `S267_gauntlet_solve.sh` writes those files under
  `rating.sh`'s names from the run's own saved list page, so the reader runs unchanged with all
  its cross-checks; `S267_gauntlet_anchors.tsv` is the solve's, not the run's.
- **The coordinator's thread-count check left `blunder-7.1.0.bin` spinning for about two
  minutes at 10:14**, after the second gauntlet's last game and before the 32+0.32 run's check,
  while nothing played; killed before that check.
- The coordinator's load figures for the second gauntlet (median 13.61, p90 14.44) differ from
  this record's (13.64, 14.48) by the quantile method or the rows taken; the reading is the same.

### Files added by the record

`S267_gauntlet_solve.sh`, `S267_gauntlet_reading.txt`, `S267_gauntlet_report.txt` (run 2's
`report.txt`, 985867 bytes), `S267_gauntlet_anchors.tsv`, `S267_gauntlet_forfeits.txt`,
`S267_gauntlet_preflight.txt`, `S267_gauntlet_run1_VOID_forfeits.txt`,
`S267_gauntlet_run1_VOID_preflight.txt`, `S267_forfeit_signatures.py`,
`S267_gauntlet_forfeit_signatures.txt`, `S267_pins.txt`, `S267_gauntlet_rerun_prereg.md`,
`S267_drift.log`, `S267_drift_forfeits.txt`, `S267_bins.txt` (both halves), `S267_ltc.log`,
`S267_ltc_forfeits.txt`, and the third row of `S267_drift.tsv`. No existing script changed.

### The archive (DEC-235)

`chesso_S267_reading_2026-12-01.tar.xz` in the owner's archive, built under `.tuning/`, `xz -t`
and `sha256sum -c` there, then moved in; its bare-name `.sha256` beside it. 17490496 bytes
(240.8 MiB unpacked), sha256
`1a09a4a0020f67dc9286be2a383bb2c017e839c9e6f79cffa890fcb94d8276f0`. It holds the four run
directories (the first gauntlet's marked VOID in the manifest), the four consoles, the three load
logs, `pins.env`, the rerun pre-registration, the four pre-launch `check` directories, the hand
solve's directory and console, and a snapshot of the coordinator's `RUNNING.md`, the one place the
`S267-BANNER-OK` lines were written. `coord/S267/record/S267_reading_MANIFEST.txt` inside it
names each part and carries the sha256 of all 63 files; every member was read back from the
archive against it. No run directory was deleted.

### Tests and docs

In the record's worktree, `tests/doctest` initialised from the main tree's clone (no network),
`build` and `build-tune` configured as `DEV_MANUAL.md` gives them, `CLANG_FORMAT_MAJOR=22`:

- `build`, fast label: **62/62** (192.9 s), and again on the tree with this section's
  placeholder in place, 62/62 (259.6 s).
- `build-tune`, fast label: first run 59/62, three `Timeout`s at 60 s --
  `test_tuner_gradient_plants_pawns`, `_threats`, `_king_safety` -- while another agent's
  `datagen` held about eleven cores (`../chesso-s352`, 1060 % CPU); `_base` took 36.8 s there
  against 5.4 s in `build`. Rerun once, the three alone but the machine still under a second
  `datagen` (1139 %): `_pawns` 44.0 s and `_king_safety` 13.0 s passed, `_threats` timed out
  again. Rerun with the machine quiet: all three passed, 14.1, 20.1 and 7.2 s, their `build`
  times. Then the whole suite with the machine quiet: **62/62** (182.3 s).
- `./clang-format.sh --check`: clean.
- `tools/plan_prose_check.py --citations` and `--touches` on this file: 0 flagged.
- `S267_gauntlet_reading.py --self-test`, run directly: 0 failures (the reader is unchanged).
- `MANUAL.md` and `DEV_MANUAL.md` checked: no flag, default, output path or behaviour changed,
  and the new script is a record under `adocs/data/` with its own header and index row, as
  `S088_solve.sh` is; neither needs a change.
- No DEC-220 block is owed: none of the four runs is an SPRT, and `tools/gate.sh` checks the
  block only when the message carries an `SPRT |` line. No `Bench:` line is owed: the record
  touches no `src/`. Every added file is under 1 MB (the largest, `S267_gauntlet_report.txt`,
  985867 bytes), against the gate's 20 MB.
