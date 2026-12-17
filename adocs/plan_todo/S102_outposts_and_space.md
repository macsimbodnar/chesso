id:         S102
goal:       outpost and space terms in the evaluation, fitted like every other constant
accepts:    one SPRT verdict for the family -- outposts and space, each screened first (DEC-259), and a family H0 bisected into the two; each fitted with every other constant frozen, held-out error reported before and after; each reads a pawn-derived fill from `pawn_entry_t` or builds it itself at every evaluation, and the step states which and prices it, adding no second pawn pass (amended 2026-11-01 on S118's landing, DEC-332 (3)); INV-5 holds, asserted by the mirror case in tests/test_evaluation.cpp; the taper keeps the divisions HEAD has (S055 read H0) and the model guard's bound still holds; the trace (tools/tuner_trace.hpp, tools/tuner_layout.hpp) gains each feature, tools/eval_model.hpp having gone at S276 (amended 2026-11-04, DEC-351), and tools/tuner_groups.hpp a group per term with the partition properties intact; the fast suite green
touches:    src/evaluation.cpp, src/evaluation.hpp, tools/tuner_trace.hpp, tools/tuner_groups.hpp, tests/test_evaluation.cpp, src/data_structures.hpp, src/eval_trace.hpp, tools/tuner_layout.hpp, tools/feature_audit.cpp, tools/truncation_scan.cpp, tools/eval_spread.cpp, tests/test_eval_trace.cpp, tests/test_eval_model.cpp, tests/test_walked_counts.hpp, tests/test_tuner_groups.cpp, tests/test_tuner_gradient.cpp, tests/test_eval_positions.hpp (widened 2026-11-04, DEC-351 (12)), tools/tuner.cpp, tools/mutants/S118_pawn_cache.py, tests/test_tuner_box.sh, DEV_MANUAL.md, adocs/data/S124_coverage_rows.cpp, adocs/data/S124_factor_gradient_rows.cpp (widened 2026-11-11, the coordinator's ruling on phase 1's question 2), adocs/data/S083_tuner_preconditions.cpp, adocs/data/S101_gradient_rows.cpp, adocs/data/S124_gradient_rows.cpp (widened 2026-12-01, the coordinator's ruling: B1, DEC-361, edits these three other steps' programs, each a copy of the case's finite difference)
excludes:   threat terms, which are S101; mobility, which exists; any term that needs a pass over the board that is not already being made -- a fixed sequence of shifts and masks over sets the term already builds, as P6's knight moves of the outpost squares, is not such a pass (amended 2026-11-04, DEC-351)
decisions:  DEC-071, DEC-259, DEC-332, DEC-351, DEC-349, DEC-352, DEC-361, DEC-364, DEC-366, DEC-367, DEC-371, DEC-372, DEC-373, DEC-374
closes:
blocks:
paused_by:
author:     the coordinator; phase 0 (research pass) by an Opus 5.5 subagent, briefed by the coordinator, 2026-11-04
done:

## Amended 2026-10-08, DEC-259: screened offline, one SPRT for the family

Each term -- and each part this file used to give a verdict of its own --
is first fitted with every other constant frozen and kept only if it lowers
held-out loss on S082's fixed validation set by more than the margin the
pre-registration states; a term that fails is recorded with its figures and
does not enter the match. The survivors ship under **one** `{0, 5}` nElo SPRT
for the family, with DEC-143's worst case and abort rule pre-registered. On
H0 or no verdict the family is bisected along a partition written in the
pre-registration, each part its own SPRT. Where this file names
`tools/eval_model.hpp` or `test_eval_model` as the tuner's mirror of a term,
S262's trace and its exact-reconstruction test discharge that clause once
S262 has landed. S263 built no per-side attack set, since no term read one;
a term here that needs one builds it once per evaluation. S039 read H0 (record `ca578de`,
revert `74d0adf`): the lazy shortcut and the clamp are kept. S122's design
waits on the owner's amendment before S121 starts (DEC-258), and that
amendment binds here.

## Amended 2026-12-01, DEC-371 and DEC-372: phase 1 landed, the screen and its SPRT reserve

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten; this section says what
replaces what, and adds to the landing section's own account of DEC-366 and DEC-367 near the end of this file.

**What is done and what is not.** Phase 1 landed at `c41996f` on 2026-12-01: the twelve cells, 24 tuner columns,
in the tree at zero weight, with DEC-361's per-column finite-difference step (B1). The accepts are not met -- no part
is screened, no SPRT is played -- and the step stays pending. The section above names S082's fixed validation set;
DEC-351 (7) to (10) put the screen on S122's regenerated corpus and its own held-out qs view instead (DEC-349 (6)),
as the draft below has it.

**Reserve.** S267's reading fell in DEC-366 (3)'s outcome (a), and DEC-372 (1) moved S102's screen out of the open
order into the reserve with S266 and S133: "S102's phase 1 stays landed and its file says so", the file is back in
`plan_todo/`, and the screen with its SPRT "returns only by a decision". The terms stay in the tree at zero weight.

**S126 does not fit them.** Replaces the landing section's "S126's research pass names S102's columns among the
parameters it may free, so the refit may fit them before any screen does". DEC-371 (2) freezes S102's 24 at zero in
S126's refit with every other column that does not ship: freed, they would put an unscreened family inside a
constants verdict, +6.74 % instructions with no attribution (DEC-371's Rejected). DEC-371 (2) placed the screen after
S126 and S127 against the refit's constants; DEC-372 (1) then moved it to the reserve.

**What a return re-reads.** Adds to the landing section's list "Stale in the draft since 2026-11-11", which already
names K, the identity rule's expected rank, its dependencies and every corpus figure:
- the base is the tree after S126, and after S127 if its lane has run: the refit moves every shipped constant
  (DEC-371 (2)), and K is refit there with K at the identity beside it (DEC-352's rule);
- the draft names S122's `corpus.tsv` as it stands; S126 trains on a copy filtered by DEC-373 (2), 406 games out, and
  reads the fixed set untouched (DEC-373 (3)); DEC-374 (3) rules that a returned screen trains on the rows the
  shipped constants were last fitted on -- S126's filtered corpus if the refit landed, S122's `corpus.tsv` if it
  did not -- and reads the fixed validation set in both cases;
- if the family lands after S126, a second, smaller refit follows it (DEC-367's consequences);
- the pre-registration states the smallest effect its run can resolve beside the effect this file forecasts
  (DEC-367, already noted in the landing section).

## Why these two and not a longer list

They are the two terms on the standard hand-crafted list that reuse work
already being done: an outpost is a square no enemy pawn can attack -- which is
the pawn-attack span the passed pawn and pawn structure terms already fill --
and space is a count over safe squares behind one's own pawns in the centre,
from the same fills. Anything needing its own pass over the board is a
different trade and is not in this step.

## The measurement risk this step carries

Both terms are known to fit well and to be worth little on their own. **No
located source prices either term alone** -- the claim that the literature's
figures for them are small was itself unsourced and is deleted (DEC-203); the
honest statement is that the literature gives no figure at all. The
expectation of a small verdict rests on this engine's own record instead: it
has measured 0, 0 and *slower* on terms adopted from published reports
(DEC-019). A verdict of zero is the expected outcome for at least one of the
two and is recorded as zero.

## Technical details (SOTA research, 2026-09-13)

S186's enrichment pass, DEC-097 as amended by DEC-137. Every figure carries a
URL or the word **unverified** with what this pass searched. Citations into
code name a symbol and no line (DEC-135). Every engine record read below is a
commit message, a pull-request body, a changelog entry, a release note or a
forum post -- never a source file and never a table (DEC-016).

### 1. State of the art

**Both terms are on the wiki, and one of them carries a published magnitude.**

- CPW *Outposts* (https://www.chessprogramming.org/Outposts, fetched
  2026-09-13) defines an outpost as "a chess term most often related to knights
  in the center or on the opponent's half of the board, defended by an own
  pawn, and either no longer attackable by opponent pawns at all" -- so the
  published definition has **three** clauses (a knight, defended by an own
  pawn, not attackable by an enemy pawn), where this step's goal states only
  the third. The page's one magnitude is **an engine's, and it is refused as a
  seed**: "Toga log user manual advocates a bonus for a knight outpost on a
  central square as 10 centipawns, but it is possible to see bonuses as large
  as 16 centipawns" -- Toga's documented constant, republished on the wiki, so
  DEC-105 as amended by DEC-134 bars it from seeding anything here. It is read
  for form -- the term is worth a small fraction of a pawn to somebody who
  shipped it -- and for nothing else, the same treatment S122 gives CPW's
  2 / 3 / 5 / 6 attack units and the Glaurung table. **No Elo figure.**
  Reachable outposts are **not** described on the page.
- CPW *Space* (https://www.chessprogramming.org/Space, fetched 2026-09-13)
  defines space as "a loosely defined evaluation feature related to square
  control, in particular center control considered by piece placement dependent
  on pawn structure", and gives the one concrete specification on the page:
  "Stockfish defines a space area bonus by the number of safe squares for minor
  pieces on the central four files on ranks 2 to 4, counting twice if on a
  rearspan of an own pawn". **No centipawn value and no Elo figure.**

**No located source prices either term alone.** The 2026-09-04 literature check
recorded both as present in Ethereal, Berserk and Stash and found no figure
for either; this pass fetched the two wiki pages and confirms neither carries
one. Berserk's 4.3.0 release note names "space" among a ten-item bundle
estimated at "about 65 Elo stronger than Berserk 4.2.0"
(https://github.com/jhonnold/berserk/releases/tag/4.3.0), which prices the
release and not the term -- the same bundle S133 reads and the same caution
applies. **So this step's old claim that "the literature's figures for them are
small" had no source and is deleted** (DEC-203): the honest statement is that
the literature gives no figure at all, and the expectation of a small verdict
rests on DEC-019's three local cases (staged generation 0, SEE pruning in
quiescence 0, capture ordering slower) and not on a published number. "The
measurement risk this step carries" above now says that.

### 2. Shape for chesso

**Departures from the wiki's definitions, stated:**

- **Outposts.** The page's form is knight-specific, requires the square to be
  defended by an own pawn, and requires it to be unattackable by an enemy
  pawn. This step's goal names only the pawn-attack-span clause. The step
  states which clauses it ships: shipping fewer than the page's three is a
  departure and changes what the term measures, and the pawn-defended clause
  is free because the same fill gives it. ~~Bishop outposts and *reachable*
  outposts are outside the page entirely and outside this step.~~ **Amended
  2026-11-04, DEC-351:** bishops on an outpost (the page's "diagonal
  outpost", named and not defined) and knights one move from an outpost (the
  page's "about to be occupied by a knight") are screened as P5 and P6, each a
  part of its own after the page's own form, their definitions chesso's own
  and said to be.
- **Space.** The page's one concrete form is Stockfish's -- central four
  files, ranks 2 to 4, safe squares for minor pieces, doubled on an own pawn's
  rearspan. That is a **description of another engine's term in a publication
  about the technique**, so its *shape* may be used (DEC-014); its weights are
  not published and would not be seeds if they were (DEC-105). The step states
  which square set it counts and why, and any departure from the page's set.

Both terms reuse the pawn-derived fills `src/evaluation.cpp` `pawn_pass` already builds -- the accepts requires the step to name which fill each one reuses rather than adding a pass, and after S121 the enemy pawn-attack span is the mobility area's input as well. **Since S118 those fills are that function's locals, over the two pawn bitboards alone, on a table miss only**: a term that reads pieces reads what `pawn_entry_t` stores, or builds the fill itself at every evaluation, and the entry is 32 bytes with two spare (DEC-332 (3)). The step says which and prices it.

### 3. Implementation sketch

- Two terms, two features, two groups in `tools/tuner_groups.hpp`, partition
  properties green in `tests/test_tuner_groups.cpp`.
- `tools/eval_model.hpp` gains each feature in the same commit.
- INV-5 is asserted by the mirror case in `tests/test_evaluation.cpp`.
- The taper is a single division if S055 has landed, and the model guard's
  bound is re-read at this step's own HEAD rather than off any sentence in a
  plan file -- the same rule S136's accepts states.

### 4. Constants and seeds

Both terms are fitted (DEC-084), both start from zero like every other new
term, and **neither takes a published magnitude**: the only one either wiki
page carries is Toga's (section 1) and DEC-105 as amended by DEC-134 refuses
an engine's constant wherever it is republished. Where a starting value is
wanted anyway -- for a sweep, or for an SPSA range -- both are **(c) the
midpoint of a range this file declares by purpose**, and both purposes are
chesso's own:

- **Outpost bonus.** A placement bonus must never be worth trading material
  for: a knight that is one square from an outpost may spend a tempo to reach
  it and must not be told to give up a pawn for it. So the declared range is
  **0 to half a pawn** on chesso's material scale (`src/eval_tables.hpp`
  `piece_value`, `PAWN` 94) -- 0 to 47, midpoint **24**, stated as a midpoint
  and never as a target. The band is wide, and that is the honest consequence
  of refusing the narrow one somebody else tuned: what ships is the fit's
  output and the band does not move it.
- **Space bonus.** Same form: the term counts squares and its per-square
  weight is bounded above by the smallest weight that would let a full board
  of counted squares outweigh a pawn, which the step writes out, with the
  midpoint stated as such.

No engine's outpost table or space weight seeds anything here wherever it is
republished (DEC-105, DEC-134).

### 5. Pitfalls

- **Zero is the expected verdict for at least one of the two** and is recorded
  as zero. That is this file's own sentence and DEC-019 is why; what changes
  above is only that no published figure supports the expectation either way.
- **Two terms, two verdicts.** The accepts says "measured separately"; a
  bundle at this expected size prices neither.
- **No new pass over the board.** A term that needs its own scan is a
  different trade and is excluded. The step names the fill each term reuses.
- **The stage decision.** Both terms are cheap-stage by construction if they
  ride the pawn fills; if either lands in the expensive stage it enters the sum
  the clamp bounds, kept by S039's H0 (record `ca578de`), and the step says
  which.
- **The outpost definition is a choice, not a detail.** Dropping the
  pawn-defended clause makes the term fire on far more squares and the fitted
  weight is then not comparable with any published one.

### 6. Measurement

One SPRT per term at the S105 regime, bounds stated in advance with the nElo
worst case and the abort rule (DEC-143), sized for a term that may measure
zero. Held-out error before and after each fit, reported. nps recorded.

### 7. Interactions

- **S121 (before)**: builds the enemy pawn-attack span both terms read, and the
  mobility area's safe-square notion is the same one space counts.
- **S125 (before)**: the pawn fills.
- **S101 (separate)**: threats; different terms, same reuse argument.
- **S055 (before, by plan order)**: the taper division count this step's model
  guard is read against.
- **S126 (block end)**: refits both.

### 8. References

- - https://www.chessprogramming.org/Outposts -- the three-clause definition
  quoted above; the Toga log user manual's 10 centipawns for a knight outpost
  on a central square, "as large as 16" -- an engine's documented constant,
  read for form and **refused as a seed** (DEC-105, DEC-134); reachable
  outposts **not** described; **no Elo figure**. Fetched 2026-09-13, page and
  footnote re-read 2026-09-13 after the fast check.
- - https://www.chessprogramming.org/Space -- the definition quoted above and
  Stockfish's square set as the page states it; **no centipawn value and no Elo
  figure**. Fetched 2026-09-13.
- - https://github.com/jhonnold/berserk/releases/tag/4.3.0 -- "space" named in a
  ten-item release bundle estimated at "about 65 Elo" for the whole release.
  Release note only.
- - `adocs/data/2026-09-04_plan_review_literature_check.md` part B3 -- outposts
  and space present in Ethereal, Berserk and Stash; no figure located for
  either.

## 2026-11-04: the research pass

Read at `2bf3ad4`, bench 5482277 reproduced in the pass's own build: counts, label readings and instruction counts only,
no fit, no match, no timing, nothing under `src/` or `tools/` changed. Revised the same day after the coordinator's fast
check (below, "What the fast check moved"). Every figure's source is adocs/data/S102_census.txt, by
adocs/data/S102_census.sh (adocs/data/S102_census.cpp), and adocs/data/S102_cost.txt, by adocs/data/S102_cost.sh
(S102_cost_sink.patch).

**What the census reads.** It reads the FEN and game columns of every corpus. It reads the result column of one: S122's
regenerated prepared training corpus (`.tuning/s122/prepared/corpus.tsv`, sha256 `04c596de...`, 6307294 rows, 137991
games, written by S331's `datagen`, DEC-349), at its own K 1.2302. Its three held-out views (`pool.tsv.{qs,root,pv}.validation`,
12000 games) and S083's corpus (the old two-fold rule's, DEC-349) are read for counts, and their labels are unread.

**How it is checked.**
- Every count is held to a square-by-square walk of its definition on every row of all five corpora: 0 differ.
- A planted span without its neighbour files turns the walk red: 48535 side-counts on 20000 rows.
- Every traced row's integer score equals `evaluate()`.

CPW *Outposts*, *Space* and *Center* were re-read on 2026-11-04 for their descriptions (DEC-221). No engine's source was
read. No position was judged: a feature is a count of men and squares picked by pawn attacks, files and ranks
(DEC-023). The proposal is `.tuning/coord/S102/decision_draft.md`.

**What the fast check moved.**
- **Space's byte.** The count is stored as its complement, so a zeroed slot reads true (below, "Where each term lives").
- **Reach.** It is defined set-wise and shown equal to the per-knight form on every row.
- **The region.** It is derived from the page, so P1's cells changed, and a flank part was added.
- **The cost.** The sink was rebuilt one change at a time.
- **Wording.** Novelty is stated per feature, and every increment carries a paired error. Finding (e) is corrected.

**The pages, as they read today** (each sentence below is the page's own).
- *Outposts* opens: "a chess term most often related to knights in the center or on the opponent's half of the
  board, defended by an own pawn, and either no longer attackable by opponent pawns at all, or otherwise, provoking to
  weaken an opponent pawn".
- It adds: "Some programmers apply a more common meaning of the word outpost, using this term in regard to a strong
  square in the center or opponent half of the board, defended by own pawn and no longer attackable by the opponent's
  pawn, occupied or about to be occupied by a knight."
- It also says: "One game commentary mentions also 'a diagonal outpost', though this subject is not expanded."
- Its "Factors influencing score" list includes "if opponent has no minors that he can exchange for an outpost piece"
  and "outpost value can be increased if it is defended by two pawns".
- *Center*: "The Center of the chessboard are the four inner squares {d4, e4, d5, e5}." The extended center "incorporates
  the next concentric ring around the center, including C- and F-file as well as third and sixth rank".
- *Space*: Stockfish's term counts "the number of safe squares for minor pieces on the central four files on ranks 2 to
  4, counting twice if on a rearspan of an own pawn". Also: "The space area bonus is multiplied by a weight, determined
  by the number of own pieces minus number of open files."

Section 1 quoted *Space*'s first sentence alone and none of *Outposts*' refinements. No page gives a number this pass
could seed from, and Toga's constant stays refused (DEC-105, DEC-134).

**The region, derived from the page (DEC-221).** "In the center or on the opponent's half of the board": the center
is CPW's four inner squares, and the opponent's half is own ranks 5 to 8. So the region is:
- own rank 4 on files d and e, the center's own-half squares;
- every square of own ranks 5 to 8, which hold the other two center squares.

The other ranks:
- **Own rank 3 is out.** It is in the extended center, which the page does not name, and in neither of the page's two
  areas.
- **Own rank 4 off d and e is out** by the page. It is measured as a departure of its own (P4).
- **Own ranks 7 and 8 are in.** Rank 8 can fire: no enemy pawn can ever attack it, so every square there is a hole, and
  an own pawn on its seventh defends it. It fires on 0.012 % of rows in 339 games, under DEC-326 (5)'s 1000, so its
  cell is rank 7's, and the 7-and-8 cell stands on 3646 games.

No engine's mask was read. The first reading used own ranks 4 to 6 on every file without deriving it. It is kept as
a comparison (the O_ variants) and proposes nothing.

**What exists.**
- **Stage one** is `src/evaluation.cpp` `cheap_score`. It sums the entry's score and `outside_pawn_terms` (S135's
  placement, S123's A and B) into the packed positional pair, takes one `taper`, adds the material untapered and
  tempo apart.
  - `pawn_pass` takes the two pawn bitboards and nothing else, and runs on a table miss only. It builds every fill
    these terms need, all as its locals, for both colours: the forward and backward fills (`white_ahead`,
    `white_behind`), the front spans, `white_beside`, the pawn attacks `white_attacks`, the attack span
    `white_attack_span` (S263) and the whole-file sets.
  - `src/data_structures.hpp` `pawn_entry_t` keeps only what outside terms read: the two pawn bitboards (the
    verifier), `passers`, the packed `score`, a byte of each side's file set, and `spare`, two bytes nothing writes.
  - So the enemy attack span (an outpost's "no longer attackable"), the own pawn attacks ("defended by own pawn", and
    space's "safe") and the rear span ("rearspan") exist only inside the pass. An outside term reads the pawn
    bitboards and rebuilds what it needs: two fills and a `neighbour_files` a side.
- **Stage two**, `evaluate_mobility_and_king_safety`, rebuilds `pawn_attacks` (two shifts a side), looks each piece's
  attack set up, and holds S101's unions `attacks_by`. S121's mobility area is the squares no own man holds and no
  enemy pawn attacks. It sits behind the lazy shortcut and under the clamp, `LAZY_EVAL_MARGIN`.
- **Nothing reads an outpost, a hole or a space count today.** The nearest terms are S135's placement counts. The rook
  file counts read the same file sets. The trapped minors read enemy pawns around the a and h files' corners. None
  reads the span.

**Where each term lives, and what it reads** (the accepts' "states which and prices it").
- **Outposts read knights and bishops**, so they cannot sit in the entry (DEC-332 (3)). They go in `outside_pawn_terms`
  and **build the span and the pawn attacks themselves at every evaluation**, from the pawn bitboards, behind a gate.
  - Storing the outpost squares instead needs 24 a side, 48 bits against the entry's 16 spare. The entry would
    outgrow DEC-332 (3)'s 32 bytes, two to a line, and S118's size would owe its DEC-266 credit again. Not proposed.
- **Space reads pawns alone** while "safe" does. `pawn_pass` computes it on a miss from fills it already makes:
  `white_behind`, the pawn attacks, the file sets.
  - The count and its open-files product go into the entry's score, free on a hit.
  - **The count is a byte a side in the entry's spare bytes, stored as 12 less the count** (a signed byte, the count
    running 0 to 24), and `outside_pawn_terms` decodes it for the one product that reads pieces. That is a
    pawn-derived value read from `pawn_entry_t`.
  - Neither term adds a second pawn pass.
- **Why the complement.** The table is zeroed every `go`, and its verifier is the two pawn bitboards alone. So an
  untouched zero slot is a hit for every pawnless board, and S118's "a hit is exact" holds only if zeros are the
  pawnless board's true entry. With no pawns the space count is 12 a side: the area's 12 squares, none on a rear span.
  - **A plain stored count would read 0 there.** The pieces product would then read 12 times the difference in
    knights to queens wrong on any pawnless board with unequal pieces, KRvK or KQvKR, in Release.
  - No guard would see it: the trace reads no table, and seeds at zero hide it from INV-6.
  - The corpus holds 155890 pawnless rows in 18063 games, 82150 of them with unequal knights to queens, and the qs view
    71517 rows, 41295 of them unequal.
  - The complement reads 12 from a zero byte. The entry's score reads 0 there, and so do the count's and its
    open-files product's parts in it, which is their pawnless value, 12 less 12.
- **The rule, for this and every later field:** every field the entry stores must read correctly from a zero slot under
  a pawnless key.
- **INV-4:** neither term is a sum over pieces that `make_move` could keep. Each is a product or a conjunction of two
  piece sets, one of them pawns, so a move by either side changes it with no O(1) delta. S135's argument for
  placement holds word for word.

**The cost** (adocs/data/S102_cost.txt). The counts sit where the proposal puts them, in the page's region, at forced
non-zero weights in an asm barrier, the score the landing's. Node counts read 5482277 and 14931387 on all twelve builds
before any count. Five interleaved `tools/perf_counters` runs, instructions only, under S122's screen's load. Each row
changes one thing over the row above it, unless it names its base:

| sink build, `S102_SINK`, instructions | `bench` | `bench 16` |
|---|---|---|
| `=1`: P1's cells and P3's hole, every call, no gate (over base) | +2.938 % | +2.971 % |
| `=3`: the narrow gate, a knight in either side's region (over base) | +1.662 % | +1.781 % |
| `=259`: the wide gate instead, a knight anywhere or a bishop in the region; the gate change alone | +3.089 % | +3.174 % |
| `=291`: + P2, the no-exchange cell | +3.416 % | +3.518 % |
| `=307`: + P5, bishops | +3.768 % | +3.880 % |
| `=371`: + P6, reach as a loop over the knights | +4.996 % | +5.133 % |
| `=435`: P6 set-wise instead of the loop (over `=307`) | +5.502 % | +5.676 % |
| `=947`: + P4, the flank cell: every outpost part, reach set-wise | +5.934 % | +6.125 % |
| `=696`: every outpost part in stage two, reach set-wise, no gate (over base) | +3.468 % | +3.670 % |
| `=4`: space, P7 and P8 on a miss, P9 decoded at every call (over base) | +1.192 % | +1.216 % |
| `=951`: every outpost part and space (over base) | +6.737 % | +6.955 % |

Spreads run 68 to 371 instructions over five runs. Read as steps, `bench` first:
- **The old `=19` row was confounded.** The gate's widening alone costs +1.43 points (+1.39 on `bench 16`). It is paid
  for bishops (a bishop in the region) and reach (a knight anywhere) together.
- **The cells' own increments:** the no-exchange cell +0.33, bishops +0.35, reach +1.23 as a loop or +1.73 set-wise,
  and the flank +0.43.
- **The proposal's outposts with reach as a loop** would read about +5.43 % (inferred, not built).

No cycle, wall or nps was read. The space row is the proposal's shape: the count and its open-files product on a
miss, the pieces product decoded at every call. Frames: S124's factor and mop-up +1.9 %, S122's parts +6.2 % to
+6.5 %, S123 +4.96 %, S125 +3.50 %.

**What the corpus holds.** Every definition is chesso's own and is said to be (DEC-221). They are in
adocs/data/S102_census.cpp's header and summarised here. White's squares are given, Black's are their mirror, and
"own rank" is the side's own. The span is every square an enemy pawn can ever attack as it advances, `pawn_pass`'s
`attack_span` of the other colour.
- A **hole** is a square of the region outside the enemy span. An **outpost** is a hole an own pawn attacks.
- **Space's area** is files c to f on own ranks 2 to 4. **Safe** means no own pawn stands there and no enemy pawn
  attacks it. **Rear** means behind an own pawn on its file, strictly.
- A term is White's count less Black's.
- **"Rows" and "rows by phase" both count rows where the two counts differ**, the rows a term reads. That is
  `differs` in the census file, beside `fires` (either count non-zero).
- **Games** are games with such a row, per cell.

| feature | rows % | games | rows by phase 0-4, 5-8, 9-12, 13-16, 17-20, 21-24, % | qs view %, games | root % | pv % | S083 % |
|---|---|---|---|---|---|---|---|
| Q_N4: knights on an outpost, own rank 4, files d and e | 1.470 | 17502 | 0.6, 1.7, 2.2, 2.1, 2.0, 1.0 | 1.393, 1812 | 1.463 | 1.440 | 1.421 |
| Q_N5: own rank 5 | 4.699 | 48972 | 2.0, 4.7, 6.0, 5.8, 6.8, 4.3 | 4.366, 4922 | 4.748 | 4.521 | 4.456 |
| Q_N6: own rank 6 | 1.431 | 18774 | 0.8, 1.9, 2.4, 2.0, 1.9, 0.6 | 1.324, 1981 | 1.470 | 1.463 | 1.217 |
| Q_N78: own ranks 7 and 8 | 0.200 | 3646 | 0.2, 0.3, 0.3, 0.2, 0.2, 0.1 | 0.181, 424 | 0.202 | 0.221 | 0.149 |
| of it own rank 8 | 0.012 | 339 | 0.0 in every band | 0.012, 50 | 0.014 | 0.023 | 0.011 |
| Q_NX: Q_N with no enemy knight and no enemy bishop of the square's colour | 1.527 | 18534 | 1.5, 3.2, 2.6, 1.8, 1.2, 0.0 | 1.512, 1884 | 1.550 | 1.849 | 1.280 |
| Q_NH: knights on a hole no own pawn attacks | 14.246 | 100165 | 15.4, 22.2, 19.4, 15.8, 12.1, 6.4 | 14.326, 9358 | 14.266 | 17.048 | 13.645 |
| O_N4W: knights on an outpost on own rank 4 off d and e (the flank) | 1.935 | 21448 | 0.7, 1.9, 2.7, 2.7, 2.9, 1.7 | 1.821, 2149 | 1.915 | 1.684 | 1.784 |
| Q_B: bishops on an outpost | 5.161 | 49211 | 5.0, 8.6, 7.1, 5.5, 5.0, 1.9 | 5.652, 4719 | 5.864 | 6.092 | 4.117 |
| Q_RCHS: own knights in the knight moves of the outpost squares no own man holds | 13.462 | 107341 | 6.9, 13.3, 16.1, 15.9, 16.1, 14.1 | 12.308, 9948 | 12.769 | 11.883 | 13.610 |
| Q_N2: Q_N with two own pawns attacking it | 0.922 | 11262 | 0.2, 0.6, 1.1, 1.1, 1.7, 1.1 | 0.872, 1130 | 0.974 | 0.876 | 0.814 |
| S_PUB: safe area squares, rear ones twice (S_P + 2 S_R) | 84.162 | 137986 | 71.9, 79.6, 87.3, 88.5, 89.5, 88.9 | 80.546, 11999 | 81.000 | 79.315 | 86.582 |
| S_XO: S_PUB times open files | 60.568 | 137022 | 71.7, 78.4, 79.0, 77.7, 64.0, 26.9 | 60.028, 11920 | 58.617 | 66.620 | 57.541 |
| S_XP: S_PUB times own knights, bishops, rooks, queens | 88.104 | 137989 | 78.3, 88.0, 90.7, 91.0, 91.0, 90.3 | 86.167, 12000 | 86.771 | 85.651 | 89.883 |

The census also reads:
- S_P and S_R apart;
- S_W1 and S_W2, the page's single weight with own pieces read as knights to queens or as every man but the king,
  below zero on 32.6 % and 17.2 % of side-rows;
- S_XM, the count times every man but the king;
- S_A, "safe" refusing any square an enemy man attacks;
- the first reading's ranks 4 to 6 variants.

**Each proposed cell stands on 3646 games or more in the corpus** (DEC-326 (5)'s 1000): the 7-and-8 cell, rank 8's
339 being tied into it. **In the qs view, the screen's instrument, two cells are thin:** the 7-and-8 cell (424 games)
and Q_N2 (1130). Q_N2 is not proposed. The 7-and-8 cell stays, being the page's region, and reads nothing (below).
DEC-259's amendment screens it like any cell: fitted with every other constant frozen, it survives only as part of a
P1 above the margin.

**What the labels read beside the shipped score.** S122's corpus at K 1.2302. Each set has its two halves free from
zero and every other weight at the shipped constants. One Gauss-Newton step on the squared error, read three ways:
- in sample;
- at the step rounded to the integers the engine ships;
- across halves: the step taken on the even-numbered games and read on the odd, the odd's read on the even, the two
  summed over all rows.

The increment of a part is the paired difference of the across-halves per-game dMSE, against the set before it, with
the whole-game error of that difference. dMSE is in 1e-6. These are readings and never fits, and the held-out views'
labels are unread.

| part, each added to the row above | in sample | rounded | across halves | its increment, paired |
|---|---|---|---|---|
| P1, Q_N4, Q_N5, Q_N6, Q_N78 | -38.77 +/- 5.02 | -38.75 | -37.02 +/- 5.05 | |
| P2, + Q_NX | -43.72 | -43.76 | -41.44 | -4.43 +/- 1.70 |
| P3, + Q_NH | -57.26 | -57.21 | -54.69 | -13.25 +/- 2.36 |
| P4, + O_N4W | -74.65 | -74.65 | -71.47 | -16.78 +/- 3.75 |
| P5, + Q_B | -87.88 | -87.90 | -84.44 | -12.97 +/- 3.06 |
| P6, + Q_RCHS | -137.43 | -137.37 | -133.89 | -49.45 +/- 5.33 |
| P7, + S_PUB | -151.67 | -149.01 | -145.34 | -11.44 +/- 3.84 |
| P8, + S_XO | -279.35 | -280.37 | -271.70 | -126.36 +/- 8.89 |
| P9, + S_XP | -346.73 | -326.36 | -338.49 +/- 14.63 | -66.79 +/- 6.26 |
| P1 to P7 and the page's single weight S_W1, the tie of P8 to P9 | -216.91 | -192.14 | -209.76 | -64.42 +/- 7.00 over P7 |

The across-halves column sits within about one error of the in-sample one in every set, so these signals are carried
by the games and not by one half's rows.

**What reads nothing**, across halves and paired:
- **The 7-and-8 cell** adds +0.32 +/- 0.27 over P1's three other cells. Split into 7 and 8 it adds +0.60 +/- 0.24
  more, worse.
- **Q_N6 alone reads -0.31 +/- 0.72**: nothing alone, while inside P1 its endgame half's step is 15.8.
- **Two pawns defending** add +1.14 +/- 0.80 over P1, and +1.47 +/- 0.67 over the first reading's O_N.
- **The first reading's rank 7** adds +0.29 +/- 0.29.

So two pawns and the ranks past 6 read worse than nothing, by up to two and a half errors, and are not cells of
their own.

**By signal instead** (Q4): reach -50.52 +/- 5.48 over P1, then the flank -15.30 +/- 3.56, the bishop -14.29 +/-
3.20, the hole -12.94 +/- 2.20, and the exchange -3.83 +/- 1.59. Each part's increment moves by under one error with
its place in the order.

**Space:**
- The count, rear squares twice, reads -13.58 alone across halves. S_P and S_R apart read -10.82: the page's doubling
  holds.
- The two weight factors apart over the tie read -128.73 +/- 8.63.
- In sample at integer weights, space with the factors apart keeps 94 % of its gain (-192.5 of -204.0), the every-man
  single weight 63 % (-80.1 of -126.2), and every man with open files apart 47 % (-104.4 of -224.3).
- The attack-aware S_A with its weight reads -21.34, against -75.03 for the pawn-only count with the same weight.

**The first reading's region.** It reads -21.49 +/- 3.90 better than P1 to P6 here, across halves. Its holes,
bishops and reach targets also cover own rank 4's flank, which only P4's knights do here (Q7).

**What these readings do not give:** the held-out loss the screen reads, any Elo, and the search's distribution of
these features. The latter is unmeasured; no `bench` census was run.

**The rank against what exists** (157683 rows, every 40th). Two forms of R^2 for each feature column:
- `feature_audit`'s form: the untapered difference regressed on the piece-square columns it overlaps.
- The tuner's view: each tapered half regressed on every existing parameter's column. 1101 of 1172 columns are live
  once the dependent ones drop, the intercept included.

"New" is 1 less R^2.

| feature | on | R^2 psqt | R^2 all, mg | R^2 all, eg | new, mg / eg |
|---|---|---|---|---|---|
| Q_N (P1's cells together) | knight+pawn | 0.219 | 0.290 | 0.255 | 71 % / 74 % |
| Q_N4, Q_N5, Q_N6, Q_N78 | knight+pawn | 0.079 to 0.272 | 0.120 to 0.375 | 0.081 to 0.297 | 63 to 88 % / 70 to 92 % |
| Q_NX | knight+pawn | 0.077 | 0.095 | 0.142 | 91 % / 86 % |
| Q_NH | knight+pawn | 0.546 | 0.505 | 0.712 | 49 % / 29 % |
| O_N4W | knight+pawn | 0.173 | 0.200 | 0.209 | 80 % / 79 % |
| Q_B | bishop+pawn | 0.200 | 0.244 | 0.311 | 76 % / 69 % |
| Q_RCHS | knight+pawn | 0.120 | 0.159 | 0.192 | 84 % / 81 % |
| S_PUB | pawn | 0.960 | 0.980 | 0.985 | 2 % / 1.5 % |
| S_XO | pawn | 0.553 | 0.611 | 0.827 | 39 % / 17 % |
| S_XP | pawn | 0.741 | 0.962 | 0.911 | 4 % / 9 % |

The outpost cells are mostly new except the hole: its endgame half is 71 % spanned by the knight and pawn tables,
mobility, threats and every other column together.

**Space's count is 96 % the pawn tables' and 98 % the whole design's.** With one pawn a file and no enemy pawn
attacking the area, a pawn's contribution to the count is a function of its square alone: a piece-square column. Its
residual is the enemy pawns attacking the area and the doubled pawns.

None reads 1, so no exact dependency is expected. `feature_audit`'s identities report decides it, and at the
landing it is expected to read the rank up by one per new column (inferred).

**The form, as this pass proposes it.** Two terms, both in stage one's positional pair before its one taper. They add
no division, so the truncation bound stays 2.875, 3.833 with tempo fitted, or S124's figures once its cells leave F.
They enter no clamp. Twelve cells, twenty-four parameters, every one linear. Each part's ground in the published
description, DEC-014's phase one, is quoted with it.

*Outposts*: the region and the definitions above.
- **P1** `outpost.knight`: knights on an outpost by cell, four cells: own rank 4 on d and e; own rank 5; own rank 6;
  own ranks 7 and 8. The page's form: "knights in the center or on the opponent's half of the board, defended by an
  own pawn, and either no longer attackable by opponent pawns at all".
- **P2** `outpost.exchange`: knights on an outpost where the enemy has no knight and no bishop on that square's
  colour. The page's factor: "if opponent has no minors that he can exchange for an outpost piece".
- **P3** `outpost.hole`: knights on a hole no own pawn attacks. A departure: the "defended by an own pawn" clause left
  out, measured as a cell of its own beside P1 and not dropped from it, so section 2's "fewer clauses changes what it
  measures" is answered by keeping both. The page's section heading is "Occupying Holes".
- **P4** `outpost.flank`: knights on an outpost on own rank 4 off files d and e. A departure: the page's region
  widened by the rest of own rank 4 (Q7).
- **P5** `outpost.bishop`: bishops on an outpost. The page's "One game commentary mentions also 'a diagonal outpost',
  though this subject is not expanded": the subject is named and not defined, so the definition, the page's clauses
  with a bishop, is chesso's own (Q1).
- **P6** `outpost.reach`: own knights in the knight moves of the outpost squares no own man holds. The page's "a
  strong square ... occupied or about to be occupied by a knight"; the rule, one move away, is chesso's own (Q2).

Not proposed: two pawns defending ("outpost value can be increased if it is defended by two pawns"), which reads
worse than nothing above, and the first reading's ranks 4 to 6.

*Space*: the page's area and doubling.
- **P7** `space.count`: S_P + 2 S_R, one cell. The page's "the number of safe squares for minor pieces on the central
  four files on ranks 2 to 4, counting twice if on a rearspan of an own pawn". "Safe" is chesso's reading, pawns
  alone.
- **P8** `space.open`: the count times open files, pawn-only, so in the entry's score.
- **P9** `space.pieces`: the count times own knights, bishops, rooks and queens.

P8 and P9 are the page's "multiplied by a weight, determined by the number of own pieces minus number of open files",
its two factors apart; the page's single multiplier is the tie w8 = -w9 (Q3). The attack-aware S_A reads less and
would sit behind the shortcut and under the clamp, so it is not proposed.

**P6, set-wise, and the census's per-knight form are one feature.** A knight is in the knight moves of a set exactly
when one of its jumps lands in the set, since knight moves are symmetric. The census computes both on every row: **0
side-counts differ of 12614588 on the corpus**, and 0 on the qs, root and pv views (2768364, 2770986, 2632332) and on
S083's corpus (12453888). The walk holds both.

**So the feature is fixed before the screen, and what is screened is what ships.** The definition is set-wise: own
knights intersected with the knight moves of the outpost squares no own man holds, eight shifts and eight masks
(adocs/data/S102_census.cpp `knight_moves`). The per-knight loop computes the same number exactly, so the code form
is phase 1's pick on cost and changes no count. The sink prices the loop 0.51 points cheaper on `bench` (0.54 on
`bench 16`). The set-wise form stays the definition and the walk's check.

**Is it "a pass over the board not already being made"?** No, in either form.
- **The set-wise form** is a fixed sequence of shifts and masks over a set the term already builds, with no loop over
  squares or men: the class of `pawn_pass`'s own fills, reading the board's kept occupancy.
- **The loop** visits the side's knights, a table lookup each, as S135's trapped minors and S123's passers visit
  their men.

**The scope amendment, drafted for the ruling.** Section 2 and `excludes:` both bar P5 and P6 as written.
- **Section 2's sentence** "Bishop outposts and *reachable* outposts are outside the page entirely and outside this
  step." becomes: "Bishops on an outpost (the page's 'diagonal outpost', named and not defined) and knights one move
  from an outpost (the page's 'about to be occupied by a knight') are screened as P5 and P6, each a part of its own
  after the page's own form, their definitions chesso's own and said to be (DEC-351)."
- **The `excludes:` line** becomes: "threat terms, which are S101; mobility, which exists; any term that needs a pass
  over the board that is not already being made -- a fixed sequence of shifts and masks over sets the term already
  builds, as P6's knight moves of the outpost squares, is not such a pass (DEC-351)".

**Seeds** are all at zero, the identity, DEC-134 form (b) as S121's and S124's: the landing is `No functional change`,
with liveness flags compiling a zero group out (S101's form). With the old constants frozen each cell is linear, so
the seed does not decide the optimum. Section 4's bands do not hold what the readings ask (Q6):
- Its outpost band is 0 to 47. The steps sit inside it but for P3's endgame half, -12 to -17, the 7-and-8 cell's,
  -9 to -17, and a few halves within 7 of zero: rank 4's endgame, rank 6's middlegame, and the exchange's and the
  bishop's endgame.
- The space count's steps run -8.0 to 0.2 in the middlegame and -1.6 to 14.9 in the endgame.
- The products' unit is a count times a count, up to 360 a side, so any non-zero integer is past a band under 94/360.

What ships is the fit's output (DEC-084). Section 4's bands stay sweep ranges.

**What S262's machinery carries and what it lacks.**
- **Carried, everything a linear positional term needs.** Its `EVAL_TRACE` call; a `SITE_POSITIONAL` row in
  `tools/tuner_trace.hpp` `term_layout`, where `exact_parts`, `smooth` and `gradient` read it with no new code; a
  block appended to `tools/tuner_layout.hpp`; groups and named parts in `tools/tuner_groups.hpp` `free_mask`, as
  `PLACEMENT_TERMS` and `CURVE_TERMS` are, held by the partition tests; ties for DEC-326 (5).
- **S124's product** (DEC-350 (5)) reaches these terms with no new code. A positional endgame weight's taper weight is
  w_eg f_c / F there.
- **Lacking: nothing in the machinery.** By hand there are three things:
  - `tools/feature_audit.cpp`'s collinearity list is written out, so the new columns join it with the tables they
    overlap;
  - `src/evaluation.cpp` `stage_one_half` gains each term's reach for the 16-bit assert;
  - `tests/test_walked_counts.hpp` gains a walk per term.
- **One blind spot, stated:** the trace build reads no table (DEC-332 (4)), so the spare bytes' hit path is invisible
  to every trace tool. The table's own tests carry it.

**The identity plan.**
- **`tools/truncation_scan` is the identity.** It holds `exact_score` to `evaluate()` on every row. Three plants each
  turn it red:
  - an outpost cell traced one off;
  - a term put on `SITE_MOBILITY` in `term_layout`;
  - the space product traced without its multiplier.
- **`tools/eval_spread` reads stage two alone.** It is blind to both terms and stays green, and its header says so.
- **A wrong count in the engine passes both**, the trace reading the engine's own variable. So the walk comes first,
  `tests/test_walked_counts.hpp` gaining `outpost_features` and `space_features` from the definitions. It is held by
  `tests/test_eval_model.cpp` "the walk counts what the engine counts", and goes red on three plants:
  - a span without its neighbour files (this pass's plant);
  - a rear span shifted the wrong way;
  - knight moves with one file mask dropped.
- **The table path, which no trace sees** (phase 1's plan):
  - **a pawnless test with unequal pieces through the table path**: KRvK and KQvKR, each mirrored, read through a fresh
    table and its zero slot, must equal `evaluate()`'s pure form. It is red on a planted plain count in place of the
    complement.
  - `src/evaluation.cpp` `pawn_entry_is_fresh` compares `spare`;
  - `spare` is initialised in `evaluate_cheap`'s and `evaluate_pawns`' local entries, and `pawn_pass` writes it on
    every fill;
  - `tests/test_evaluation.cpp` "a hit answers from the entry" gains a planted spare byte that must move the score;
  - "the same pawns with other pieces read their own terms" gains pairs that differ in an outpost cell and in the
    pieces product;
  - "a mirrored position reads the same through one table" covers the bytes' colours.
- **INV-5:** "the outpost family's counts mirror exactly" and "the space family's counts mirror exactly", beside the
  passer, structure and threat cases.
- **INV-6 at the landing:** `tools/search_bench.py` identical, and bench unchanged at the seed.
- **The trace's own tests:** "the positions move every term both ways" gains positions for each new cell, a pawnless
  pair among them, and "every coefficient is the count its index names" gains the cells.

**The screen, as proposed: a pre-registration draft** (S122's and S124's form). Nothing here is fixed until the
coordinator writes the screen's script and this becomes its header.
- **The corpus.** S122's regenerated prepared corpus, at the landed tree's own K, re-read after S122 and S124 land.
  The instrument is its own held-out qs view, DEC-350 (7)'s.
- **The identity rule before any fit.** `feature_audit --free outposts,space`: every new column non-zero, and the
  rank up by 24 on the landed tree's, expected and decided by the run. On S124's phase 1 tree that is 1118 + 24 of
  1214.
- **Parts P1 to P9**, in the order above, each by `--only` with the earlier survivors live and the old constants
  frozen. Each is paired against its predecessor: the landed tree, plus the survivors so far.
  - **Kept iff d > m, where m = max(1.645 sd(d_s), 2e-6)** over five quarter samples. That is DEC-331 (6)'s rule as
    DEC-344 (3) and DEC-350 apply it: the margin is the five samples' own spread, with a floor at 2e-6.
  - Every fit runs `--epochs 20000 --report 100 --patience 20` (DEC-345 (1)).
  - Each d is read at the fit's weights and again at the integers the engine ships. A part kept at real weights alone
    stops for the coordinator.
- **The cost.** `S102_cost.sh`'s sink at the survivors' bits. It decides nothing; the verdict carries it.
- **The SPRT.** One `{0, 5}` nElo of the survivors, at 8+0.08, Hash 16, `books/noob_3moves.epd`, concurrency 12, against
  the landed tree (DEC-259 (b)).
  - DEC-143's worst case is 41861 games, 19.84 h at 2110 games an hour, at the midpoint; 25591 games, 12.13 h, on a
    bound; the cap is 20950 rounds, 41900 games, 19.86 h.
  - The abort rule is S101's: a time-forfeit rate past 1.0 % on either side, a crash or a disconnect, mains power lost,
    another load on the machine, a banner not the pinned one, or 40 h with neither bound.
  - An A/A of 1000 games comes first if the harness moved since the last.
  - The open DEC-171 findings at the run's HEAD are named by id.
- **On H0 or no verdict:** the accepts' bisection into the two terms, in order, each `{0, 5}` against the landed tree,
  survivors only. A is outposts, at the screen's fit of its last survivor. B is space, refit with the outpost
  weights at zero.
- **Machine hours, inferred and not timed.** S122's screen's own margin fit wrote epoch 1700 at 22:28:20 and epoch 4300
  at 22:41:23, so 0.30 s an epoch on 6307294 rows of 38.34 entries, 50 free, the machine shared with this pass's niced
  work.
  - A part's six fits are about 2.25 full-corpus fits: about 28 min at a linear part's patience (about 2500 epochs,
    S122's figure), 3 h 45 m on the cap.
  - Nine parts: about 4 h 15 m typical, 34 h worst. The identity rule and K are minutes, and the cost about 1 h.
  - The SPRT is 12.1 to 19.9 h, so about 17 to 25 h in all, and up to 55 h.
  - H0 adds up to two verdicts of 19.9 h.

**Interactions.**
- **S122 lands first.** Its terms are stage two's, behind the shortcut and under the clamp. These are stage one's, so
  its curve, its margin re-derivation (DEC-324) and `eval_spread`'s reading are untouched, and this family's fits
  freeze S122's fitted constants. S122's `ks_defenders` reads own minors' attacks in the zone, and the outposts read
  own minors in the region. The two meet only where the king stands that far up; the walk and the screen hold them
  apart.
- **S124's factor on E1.** E1 is the material plus `eg_value` of the positional pair, and both terms land in that pair.
  So in a scaled cell their endgame halves are scaled by f_c / F (reading A), and the tuner's product (DEC-350 (5))
  covers their endgame weights as written. Their endgame weights move E1's sign, which picks the cell; both candidate
  cells are traced, so nothing goes stale. OCB_PURE has no knight, so only P5 fires there. Space fires in every cell.
  - Putting these terms outside E1 would need a site and a division of their own, against the accepts' "keeps the
    divisions HEAD has", so they stay inside it.
  - Phase 1 rebases on S124's landing: `PARAM_COUNT` 1190 to 1214, and S124's 16-bit and int32 headroom asserts gain
    these terms' reach.
- **Mobility and threats.** S121's knight cells count squares no enemy pawn attacks. S101 owns attacks on enemy men,
  and an outpost knight cannot be S101's hanging man. With every mobility and threat column in the regression, the
  outpost cells stay 63 % to 92 % new, the hole aside (49 % and 29 %), per the table above. No column is shared,
  so the fit prices the overlap and nothing is double-counted by construction.
- **The clamp and the lazy margin.** Stage one's terms are outside the clamped sum, so |`evaluate` - cheap| <= the
  margin holds by construction. The cheap score moves, which changes the nodes the shortcut takes: a play change the
  SPRT reads. Were outposts ruled into stage two (Q5), they would enter the clamped sum, and DEC-324's re-derivation
  would bind here too.
- **S133's king-relative tables**, later. Pawn tables indexed by a king bucket would span more of space's count, which
  the flat tables already span to 98 %. Knight tables by bucket may take some of P1, and of the hole, which the
  tables already span most. S133's research pass should re-read these readings and R^2 at its tables, and S126 refits
  both.
- **S135's placement.** The open-files factor reads the file sets the rook counts read. The trapped minors stand on the
  a and h files at own ranks 6 to 8, so only a trapped minor there can also count here, and the fit prices that
  overlap.

**Questions**, each in DEC-265's form; the draft carries them as proposals. **None is the owner's.** Each amends this
step's text or a coordinator's ruling, and no owner's decision. Reserved to the owner at the landing, as DEC-344 (9)
lists them for every evaluation family: `EXACT_FLOOR` under 157, `MATE_IN_THREE_FLOOR` under 11, or a mate-carry
ceiling rising by more than 2 (DEC-299, DEC-303, DEC-330, DEC-343). These are read only if the candidate moves them.

1. **Bishops on an outpost (P5). The coordinator's.** *Why:* section 2 bars it (the amendment above). The page names "a
   diagonal outpost" and does not define it. Across halves it adds -12.97 +/- 3.06 over P1 to P4, on 49211 games.
   - *(a)* Screen it as P5, chesso's definition, the page's clauses with a bishop. It costs +0.35 % on `bench` over
     the no-exchange row, beside its share of the wider gate's +1.43, and the screen decides.
   - *(b)* Leave it out and record the reading as a lead: 0 h, and whatever it carries is unmeasured.

   **Recommended (a).**
2. **Reach (P6). The coordinator's.** *Why:* it is the largest outpost signal, -49.45 +/- 5.33 over P1 to P5. The page
   says "about to be occupied by a knight" without a rule. Section 2 and the `excludes:` line bar it as written.
   - *(a)* Screen it as P6, defined set-wise, the form shown equal to the census's on every row. It costs +1.23 % on
     `bench` as a loop over the knights and +1.73 % set-wise, each over the bishops row (+1.25 and +1.80 on `bench
     16`), beside its share of the wider gate's +1.43. The two forms read the same feature on every row, so the code
     form is phase 1's pick on cost. Neither is a pass over the board (above).
   - *(b)* Leave it out, as a step of its own.

   **Recommended (a):** what is screened is what ships, and the stamp says the rule is chesso's own.
3. **Space's weight. The coordinator's.** *Why:* the page gives one multiplier, own pieces less open files, and does not
   say what "own pieces" counts. Across halves, the two factors apart read -128.73 +/- 8.63 over the tie. At integer
   weights the factors apart keep 94 % of their in-sample gain, the every-man single weight 63 %.
   - *(a)* The page's single multiplier, with knights to queens.
   - *(b)* The same, with every man but the king.
   - *(c)* The factors apart, P8 and P9, with the page's form as the case w8 = -w9.
   - *(d)* (c) with P9 tied to -P8: the page's form exactly.

   **Recommended (c):** a superset whose special case is the page's, each factor screened alone, robust to rounding.
   It departs from the page's coefficients, and the stamp says so.
4. **The order of the parts. The coordinator's.** *Why:* a later part gets credit only for its increment (DEC-344 (3)'s
   reasoning). *(a)* Described first: the page's definition and its factor, then the departures (hole, flank, bishop,
   reach); for space the count, then the weight's factors. *(b)* By signal: reach, the flank, the bishop, the hole, the
   exchange. Every increment moves by under one error between the two orders (above). **Recommended (a):** the
   described form claims what it carries, and each departure earns over it.
5. **The outposts' stage. The coordinator's.** *Why:* every outpost part costs +5.93 % in stage one (reach set-wise,
   the wide gate) and +3.47 % in stage two, where the sink recomputes what the mobility loop holds (+6.13 % and +3.67 %
   on `bench 16`). Stage two would read reach off that loop nearly free (inferred).
   - *(a)* Stage one, the step's "cheap-stage by construction": no clamp, every node sees the term.
   - *(b)* Stage two: under the clamp and skipped by the shortcut on about half of lazy calls, and DEC-324's margin
     re-derivation binds on this family too.

   **Recommended (a).**
6. **Section 4's bands and the integers. The coordinator's.** *Why:* the bands exclude the signed steps the readings
   ask for, and no non-zero integer weight on a product fits them.
   - *(a)* The bands stay sweep ranges and the fit ships signed integers (DEC-084). The screen reads each d again at the
     integers. The whole family's step keeps 94 % of its in-sample gain there (-326.4 of -346.7).
   - *(b)* A fixed-point divisor for the products: one more truncating division and the bound moves, against the
     accepts' "keeps the divisions HEAD has".

   **Recommended (a).**
7. **The region's departure (P4). The coordinator's**, new with the derived region. *Why:* the page's region leaves out
   own rank 4 off d and e. The flank's knights add -16.78 +/- 3.75 over P1 to P3, and the first reading's region, whose
   holes, bishops and reach targets also cover the flank, reads -21.49 +/- 3.90 better than P1 to P6.
   - *(a)* P4 as proposed: the flank's knights, one cell, a departure.
   - *(b)* No flank: the page's region exactly, and the flank's reading unmeasured by the screen.
   - *(c)* The flank for every outpost feature: three more cells (holes, bishops, reach targets on the flank), not read
     by this pass.

   **Recommended (a):** one measured cell, and (c) waits on a reading it does not have.

**Findings beyond the step, not fixed here.**
- (a) Section 1 quotes half of *Space*'s concrete form and none of *Outposts*' refinements (above).
- (b) The accepts still names `tools/eval_model.hpp`, deleted at S276; the 2026-10-08 amendment discharges it. The
  step's `touches:` lacks what this design needs: `src/eval_trace.hpp`, `tools/tuner_layout.hpp`,
  `tools/feature_audit.cpp`, `tools/truncation_scan.cpp` and `tools/eval_spread.cpp` (headers),
  `tests/test_eval_trace.cpp`, `tests/test_eval_model.cpp`, `tests/test_walked_counts.hpp`,
  `tests/test_tuner_groups.cpp`, `tests/test_tuner_gradient.cpp`, `tests/test_eval_positions.hpp`.
- (c) Section 7's "S121 (before): builds the enemy pawn-attack span both terms read" is stale. S121's mobility reads the
  enemy pawn attacks, and the span is `pawn_pass`'s since S263.
- (d) `pawn_entry_t`'s `spare` is never written today. `evaluate_cheap`'s local entry leaves it indeterminate, and
  `pawn_entry_is_fresh` does not compare it. This is harmless while nothing reads it. Phase 1's plan above closes all
  three before anything stores there.
- (e) S122's phase 1 estimates "about 0.87 s a part-epoch", a part being six fits, about 2.25 full-corpus fits. Like for
  like, its screen's own log reads 0.30 s a full-corpus epoch, so 0.87 / (0.30 x 2.25) is about 1.3: its machine-hour
  figures, and S124's taken from them, may run about 1.3 times long (inferred, not timed).

**Unmeasured or inferred, flagged.**
- No fit ran: every "the fit would" is inferred.
- The label readings are a single Gauss-Newton step, in sample and across halves, at the corpus's own K; held-out
  loss is the screen's.
- The search's distribution of these features is unmeasured.
- The cost rows are a sink's instructions.
- No part's Elo, no nps.

## 2026-11-04: the ruling, DEC-351

The research pass, revised after the coordinator's fast check, is ruled in DEC-351. Every item of the decision draft
is taken as written, (1) to (13), and every question takes the pass's recommendation:
- Q1 (a), bishops on an outpost screened as P5;
- Q2 (a), reach screened as P6, defined set-wise; the code form, set-wise or the per-knight loop, is phase 1's pick on
  cost, the two reading the same count on every row of five corpora;
- Q3 (c), the page's weight with its factors apart, P8 and P9; the page's own form is the tie w8 = -w9;
- Q4 (a), the page's definition first, each departure after it;
- Q5 (a), outposts in stage one, outside the clamp, at about 2.5 points of instructions over stage two;
- Q6 (a), seeds at zero, the fit ships signed integers (DEC-084), and each part's gain is read again at them;
- Q7 (a), the flank's knights alone as P4, a departure measured as one.

**Changed in the step's own text, history kept (DEC-348):** section 2's sentence on bishop and reachable outposts,
the `excludes:` line, the accepts' `tools/eval_model.hpp` clause (the file went at S276; the trace takes each
feature), `touches:` (draft item (12)) and `decisions:`. Section 7's sentence that the enemy pawn-attack span is
S121's input is stale: S121 reads the enemy pawn attacks, and the span is `pawn_pass`'s since S263 (the pass's
finding (c)).

**The pawn entry's rule binds every later field:** a field `pawn_entry_t` stores must read correctly from a zero slot
under a pawnless key, because the table is zeroed every `go` and verified by the pawn bitboards alone. Phase 1 builds
the pawnless table test, red on a planted plain count, before anything stores in `spare`.

**Order.** Phase 1 is built on S124's landed tree and the screen runs after S124's fits. Every reading here is
re-read on the landed tree, at its K and through its trace.

**Unmeasured at this ruling:**
- every fit and every held-out loss: the readings are one Gauss-Newton step per set, in sample and across halves, on
  the training corpus at K 1.2302;
- the search's distribution of the features;
- cycles and nps: the cost rows are a sink's instructions;
- every part's strength.

## 2026-11-06: phase 1 starts, the coordinator

Worktree `../chesso-s102p1`, branch `s102p1`, at `ef866de`. That tree has S124 phase 1 landed at its identity, and
S124's screen is still running. One Opus 5.5 subagent builds the family at its identity under DEC-351:
- seeds at zero, in no expression, INV-6 against the parent;
- the trace and the tuner groups;
- the pawnless-table test, red first;
- the census, and each guard seen red on its plant.

It runs no fit or match. If S124's candidate lands first, phase 1 rebases onto it, re-deriving its goldens, as S124 did
onto S122.

## 2026-11-06: phase 1 paused for a shutdown

One Opus 5.5 subagent, coordinated; worktree `../chesso-s102p1`, branch `s102p1` at `42f2aa7`, staged and not committed.
Stopped at the coordinator's word for a machine shutdown. Nothing fitted, played or timed; no process left running.

**Built** (DEC-351 (1) to (7), seeds at zero):
- `src/evaluation.hpp`: the definitions block (region, span, hole, outpost, the six outpost parts, space's area, safe,
  rear, count and two products), `outpost_feature_t` (9), `space_feature_t` (3), the weights' externs, `outpost_space_t`,
  the accessors `outpost_space_counts()` and `pawn_entry_collected()`, the packed scores' externs.
- `src/data_structures.hpp`: `pawn_entry_t`'s `uint16_t spare` becomes `int8_t white_space_less, black_space_less`, the
  count stored as `SPACE_PAWNLESS` (12) less it; the zero-slot rule stated; `pawn_entry_space()` decodes. Two fields and
  not an `int8_t[2]`: the array moved `evaluate(board)`'s and `evaluate_lazy(board, ...)`'s frame layout at the identity
  (objdiff read them `differs`); two fields read them `identical`.
- `src/evaluation.cpp`: the weights at zero, per-part liveness flags; `outpost_space_half()` in `stage_one_half()`'s
  bound; the squares built from the definitions (`squares_where()`), the set-wise `knight_moves()`; space in `pawn_pass()`
  (P7 and P8 into the score, the bytes stored only where P9's reader is compiled in); `outpost_terms()` (behind the gate,
  reach set-wise for now) and `space_pieces_term()` in `outside_pawn_terms()`; `pawn_entry_is_fresh()` value-initialises
  and compares the two bytes; `evaluate_pawns()`' entry value-initialised.
- `src/eval_trace.hpp`: `TERM_OUTPOST`, `TERM_SPACE` after `TERM_MOPUP`.
- `tools/tuner_layout.hpp` (OUT_/SPC_ blocks after EGS, `PARAM_COUNT` 1190 -> 1214, `SPACE_END` asserted last),
  `tools/tuner_trace.hpp` (two `SITE_POSITIONAL` rows), `tools/tuner_groups.hpp` (groups `outposts`, `space`; parts
  `outpost.knight` .. `outpost.reach`, `space.count`, `.open`, `.pieces`; tie rows `outpost_<half>`, `space_<half>`),
  `tools/tuner.cpp` (header emits `outpost_mg/eg`, `space_mg/eg`; usage), `tools/feature_audit.cpp` (column names,
  support lines for both families, mop-up's support ended at `TERM_OUTPOST`, twelve collinearity targets).
- `tests/test_walked_counts.hpp`: `outpost_space_features()`, the walk, per-knight reach. Not yet read by any case.
- `tests/test_tuner_groups.cpp`: the last-block assertion names S102's space, the block table gains both groups, a
  partition case for the nine parts, a tie case. `tests/test_tuner_box.sh`: the factors read as the 13 before S102's 24.
- `tools/mutants/S118_pawn_cache.py` PT03: its key tag moved from `spare` to `white_space_less` (8 bits of the key).
- `adocs/data/S102_coverage_rows.cpp`: S124's coverage program adapted (BASE_ROWS 124, S102's 24 needs). Not yet built
  or run.

**Verified so far:**
- `chesso bench` 4707943 in `build/`.
- objdiff (S124_objdiff.py's form) against `42f2aa7`'s `evaluation.cpp.o` (`.tuning/s102/ref/build`, a `git archive`
  build): every search-reached function identical, `pawn_pass<false>` among them; what differs is the collecting
  instantiations and accessors (`evaluate_pawns` inlined into the six accessors, `pawn_pass<true>`,
  `outside_pawn_terms<true>`, the two new accessors). S102_objdiff.py, with those exempted and the reason, is not written.
- `test_tuner_groups` green (21 cases) after the edits above.
- `ctest -L fast` in `build/` before the test edits: 55 of 60. Red: `test_tuner_groups`, `test_tuner_box` (both fixed
  since, box not re-run), `test_eval_trace` ("the positions move every term both ways": outpost cells 0, 2 and 6 never
  non-zero), `test_tuner_gradient` (non-vacuity: ten S102 parameters with zero gradient over the 124 rows; the factor
  case's non-vacuity loop runs `MOP_MG_BASE` to `PARAM_COUNT` and so now reads S102's middlegame halves, whose intent is
  S124's family alone), `test_tuner_gradient_plants_threats` timed out at 60 s under the screen's load. The main
  gradient case's worst is unchanged, 8.60521e-7 at 984; the factor case reads 7.23043e-7 at 1202 (`outpost_eg[3]`)
  over 506 parameters.

**Half-done / not started:** the coverage block (build and run S102_coverage_rows on S083's corpus); the factor case's
loop end (`ENDGAME_SCALE_END`, to be stated as a test correction); the walk cases in `test_eval_model`; the INV-5 mirror
cases and the pawn-table cases (zero slot byte for byte, KRvK/KQvKR through a fresh table, the planted byte) in
`test_evaluation`; `test_eval_trace`'s coefficient case for TERM_OUTPOST and TERM_SPACE; `build-tune/` not built; the
census check, objdiff script, INV-6 search_bench, cost sink (set-wise against the loop, Q2), plants script and patch
(plain-count plant, forced build), DEV_MANUAL, goldens, the pre-registration draft, specs wording; format and prose gates.

**Next steps, in order:** rebuild `build/`; S102_coverage_rows over S083's corpus, append its block; fix the factor
case's loop end; the remaining tests, each seen red on its plant; `build-tune/`; then the readings and data files above;
then the gates and the deliverable diff. No reading was in flight; the reference build in `.tuning/s102/ref` is reusable.

## 2026-11-11: phase 1

One Opus 5.5 subagent, coordinated, resuming the paused work; worktree `../chesso-s102p1`, branch `s102p1` at `42f2aa7`,
the diff staged and not committed. DEC-351's items (1) to (7) built at the identity -- all 24 weights zero, each part in
no expression of the search's evaluation -- so the landing is `No functional change`, bench 4707943 in both builds.
Nothing fitted, played or timed; instruction counts only, under S124's screen's load, every run at nice 15. Every
definition is chesso's own and stated in `src/evaluation.hpp` (DEC-221); no page gives a number and none was taken;
every forced value in a plant or a sink is written where it is used and derived from nothing.

### The design as built, DEC-351

- **Outposts** (`src/evaluation.cpp` `outpost_terms`), in `outside_pawn_terms` and so at every evaluation, stage one's
  positional pair, inside S124's E1: the region (own rank 4 on d and e, own ranks 5 to 8), the cells and the flank built
  from the definitions at compile time (`squares_where`); the enemy span and the own pawn attacks built from the two
  pawn bitboards, the fills `pawn_pass` makes; the six parts P1 to P6, each computed only where its weights are live,
  in the trace build, or when collecting (S101's liveness form). **The gate**: no knight where a live part reads one
  (in the region, on the flank, or anywhere once reach is live) and no bishop in the region, and every count is zero
  and no pawn set is built. The collecting instantiation passes the gate and fills the hole and outpost sets whatever
  the men, for the mirror case.
- **Reach, set-wise, by cost (DEC-351 Q2):** own knights in `knight_moves` of the outpost squares no own man holds,
  eight shifts and eight masks. The sink reads the per-knight loop dearer here, +0.630 % on `bench` and +0.635 % on
  `bench 16` over the set-wise form (below, "The cost"), so the landed form stays; the walk checks it per knight.
- **Space** (`pawn_pass`): each side's count from fills the pass already makes (safe = the area less own pawns and the
  enemy's pawn attacks; rear = the backward fill one rank further back), P7 and P8 into the entry's score on a miss,
  and the count stored in `pawn_entry_t` as `SPACE_PAWNLESS` (12) less it, two `int8_t` fields where `spare` was;
  `space_pieces_term` decodes it at every evaluation for P9. No second pawn pass; no pass over the board.
- **The zero-slot rule** (DEC-351 (5)) stated over `pawn_entry_t` (`src/data_structures.hpp`); `pawn_entry_space`
  decodes. `pawn_entry_is_fresh` (Debug) compares the two bytes and value-initialises its fresh entry;
  `evaluate_pawns`' entry and the two new accessors' are value-initialised. **Departure from the research pass's plan,
  stated:** `evaluate_cheap`'s local entry is **not** value-initialised. The bytes are written by the pass wherever
  their one reader is compiled in (`space_stored` covers every instantiation in which `space_pieces_term` reads), so no
  path reads them unwritten; `pawn_entry_t entry{}` there moved `evaluate()`, `evaluate_cheap()` and
  `evaluate_lazy()` by two instructions each, which INV-6's object-code half refuses. A comment at the site says so.
- **The 16-bit bound**: `outpost_space_half` joins `stage_one_half` with each count's reach (a cell's squares or 15
  men; space 24, 24 x 8, 24 x 15), zero at the identity.
- **Accessors, not on the hot path:** `outpost_space_counts()` (the two collecting passes, space decoded from the
  entry the pass wrote, as the search reads it) and `pawn_entry_collected()`. `outpost_space_t`'s unused `area_safe`
  was dropped: nothing wrote it.
- **Tuner:** `PARAM_COUNT` 1190 -> 1214, `OUT_` and `SPC_` blocks after `EGS_`, `SPACE_END` asserted last; groups
  `outposts` and `space`; parts `outpost.knight` .. `outpost.reach`, `space.count`, `space.open`, `space.pieces`;
  tie rows `outpost_<half>` and `space_<half>` (the page's single weight is `space_<half> 2 1 -1`); the header emits
  `outpost_mg/eg` and `space_mg/eg`; `TERM_OUTPOST` and `TERM_SPACE` on `SITE_POSITIONAL`; `tools/feature_audit`
  support lines for both families and twelve collinearity targets. `tests/test_tuner_box.sh` reads the factors as the
  13 before S102's 24. `tools/mutants/S118_pawn_cache.py` PT03 tags the key in `white_space_less`.

### The walk and the census as a check

`walked_counts::outpost_space_features()` walks every definition square by square from the placement, sharing no code
with the engine (no fill, shift or mask), and reach knight by knight. `tests/test_eval_model.cpp` "the engine counts the
outposts and space the walk counts" over S101's population: 12127 positions, every count compared per side, the rarest
non-zero on 26 (a precondition floor of 20); "the walk and the engine count the outposts and space by hand": fourteen
placements from the definitions, each also mirrored, every cell reached by each side, space asserted on two. Green on
first run; the plants say each can fail.

**The census as a check** (`adocs/data/S102_count_check.cpp`, `adocs/data/S102_counts_check.txt`): over S083's corpus
(sha256 2e0e3de9...) and S082's three fixed views, read in place, every row's engine counts against the walk and
against the trace's coefficients: **0 rows differ** in 6226944 + 1015332 + 1015607 + 988086. On S083's corpus the
twelve `differs` shares read the research pass's `S083 %` column to the third decimal, every one (Q_N4 1.421 to S_XP
89.883): the landed definitions are the ones the pass read.

### INV-6

`chesso bench` 4707943 in `build/`, in `build-tune/` and at `42f2aa7`. `tools/search_bench.py` against `42f2aa7`'s
binary (`.tuning/s102/ref`): depth 9 c3d5 25473 / e2a6 127664 / d7c8q 34197, depth 12 c3d5 94541 / e2a6 353715 /
d7c8r 409231, node counts and best moves identical. `adocs/data/S102_objdiff.py` over the two `evaluation.cpp.o`:
exit 0, every function the search reaches identical once the padding is dropped (`evaluate`, both `evaluate_lazy`,
`evaluate_cheap`, `pawn_pass<false>` among them); what differs or is new is the collecting instantiations and the
accessors, each exempted by name with the reason in the script's docstring (`adocs/data/S102_inv6.txt`).

### The cost, INV-4, and reach's code form

`adocs/data/S102_phase1_cost.sh` (`S102_phase1_cost.patch`): the landed `outpost_terms`, the pass's space block and
`space_pieces_term` run with every part on and forced weights into an asm barrier, the score the landing's; node
counts 4707943 and 11777699 on all six builds before any count; five interleaved `tools/perf_counters` runs,
instructions only (`adocs/data/S102_phase1_cost.txt`):

| sink build, instructions | `bench` | `bench 16` |
|---|---|---|
| every outpost part, reach set-wise (`S102_SINK=1`, the landed form) | +5.738 % | +6.018 % |
| every outpost part, reach a loop over the knights (`=2`) | +6.404 % | +6.691 % |
| space, P7 and P8 on a miss, P9 every call (`=4`) | +1.033 % | +1.043 % |
| outposts set-wise and space (`=5`) | +6.247 % | +6.532 % |
| outposts by the loop and space (`=6`) | +6.806 % | +7.096 % |

Spreads 291 to 4159 instructions over five runs. **The loop reads +0.630 % (`bench 16` +0.635 %) over set-wise**, the
other way from the research pass's sink, which read it 0.51 points cheaper on its own code shape (its own region and
gate, its loop in another function); why the two differ is not investigated. So reach stays set-wise. The landed
family set-wise reads +6.25 % against the research pass's +6.74 % (`=951`). Measured on the tree before clang-format
reflowed `src/evaluation.cpp`; the patch was regenerated on the formatted text, the lines it copies whitespace apart.
No cycle, wall or nps read: the verdict carries the cost.

### Guards, each seen red on a plant

`adocs/data/S102_phase1_plants.sh` on a scratch copy of the working tree with `adocs/data/S102_phase1_plants.patch`: a
`plants` build (the plant by `S102_PLANT` at run time, every weight zero) and a `forced` one (`-DS102_FORCED`, all 24
off zero, both signs); `adocs/data/S102_phase1_guards.txt` has every run's tally.

| guard | plant (`S102_PLANT`) | read |
|---|---|---|
| the walk, `test_eval_model` "the engine counts the outposts and space the walk counts" and "... by hand", `plants` build | none | green, 316755 assertions |
| | 1 the span without its neighbour files | red: 2541 checks, both cases, the first `engine.outpost[side][f] == walk.outpost[side][f]` |
| | 2 White's rear span shifted the wrong way | red: 11035 checks, both cases, `engine.space[side][f] == walk.space[side][f]` |
| | 3 a knight jump wrapping from h to a | red: 39 checks, the population case (reach) |
| | 4 Black's region read as White's | red: 8361 checks, both cases |
| INV-5, `test_evaluation` "the outpost family's counts mirror exactly" and "the space family's counts mirror exactly", `plants` | none | green, 961119 assertions |
| | 1 | **green**: the defect is symmetric, and the walk reads it (above) |
| | 2 | red: the space case, `mirror.space[WHITE][f] == family.space[BLACK][f]` |
| | 3 | red: the outpost case, `mirror.outpost[BLACK][f] == family.outpost[WHITE][f]` |
| | 4 | red: the outpost case, `mirror.holes[BLACK] == mirror_ranks(family.holes[WHITE])` |
| the zero-slot rule, `test_evaluation` "a pawnless structure's entry is the zero slot" and "a pawnless board with unequal pieces reads its space from the zero slot", `plants` | none | green, 49 assertions |
| | 5 the count stored plain | red: 15 checks, both cases, the first `entry.white_space_less == 0` |
| `test_eval_trace` "every coefficient is the count its index names", `plants` | none | green, 1913409 assertions |
| | 7 a cell traced into its neighbour's index | red: 2962 checks |
| | 9 the open-files product traced without its multiplier | red: 625 checks |
| `test_tuner_groups` "the outpost and space parts partition their groups", `plants` | none | green, 13406 assertions |
| | 10 `outpost.hole` read as the exchange's column | red: 8 checks |
| the identity, `test_eval_trace` "the trace reconstructs evaluate() exactly, clamp included", `forced` | none | green, 12019 assertions |
| | 7 | red: 1404 checks, `exact_score(...) == stm * engine` |
| | 8 the outposts on the mobility site | red: 465 checks, the same |
| | 9 | red: 631 checks, the same |
| the table, `test_evaluation`'s "a hit answers the space count from the entry's byte", "a pawnless board with unequal pieces ...", "the same pawns with other pieces read their own terms", "a mirrored position reads the same through one table", "every test position reads the same through the table", `forced` | none | green, 59807 assertions |
| | 5 | red: 18 checks, three cases: "a pawnless board with unequal pieces ...", "a mirrored position ..." and "every test position ..." |
| | 6 the product's reader recomputes and ignores the byte | red: 1 check, "a hit answers the space count from the entry's byte" (`CHECK_NE`) |
| INV-5 on the score, `test_evaluation` "colour symmetry over every test position", `forced` | none | green, 10793 assertions |
| | 2 | red: `score == mirrored_score` |
| | 4 | red: the same |
| `chesso_engine` against `chesso_engine_trace`, `evaluate()` row for row over S083's corpus, `forced` | none | green: 0 rows of 6226944 differ |
| `chesso_engine` through the table against its pure form, the table **kept** across rows, `forced` | none | green: 0 differ |
| | 5 | **green**, 0 differ: blind, below |
| the same, each row's slot **fresh**, `forced` | none | green: 0 differ |
| | 5 | red: 20092 rows of 6226944 differ |
| `truncation_scan` over S083's corpus, `forced` | none | green: 6226944 rows, 106295 past 2.0, worst 2.875, 0 past their own bound |
| | 7 | red: refused at its first disagreement, -77 against -74, `r1bqkb1r/pp3ppp/1Pn5/2pp4/Q7/N4P1P/P2P1PP1/1RB1KB1R w` |
| | 8 | red: -187 against -188, `r4rk1/Np1b1ppp/1q2p3/2p5/2B5/3Q1P1P/Pb1P1PP1/1R3RK1 b` |
| | 9 | red: 45 against 41, `r1bqkb1r/pppppppp/2n5/4n3/1PP5/N6P/P2PPPP1/1RBQKBNR b` |

At the identity "a hit answers the space count from the entry's byte" asserts the other way, `CHECK_EQ`: the planted
byte moves nothing, since no reader is compiled in. The bound case is not run on the `forced` build: its precondition,
the pinned rows at the bound, holds at the shipped constants and not at forced ones (its first run read `worst > 2.8`
false there, every row inside its bound), and `truncation_scan` reads the bound on every corpus row instead.

Two plants are read green by one guard and red by another, as designed: plant 1 (the span without its neighbour
files) is symmetric, so the mirror case is green and the walk red; plant 5 (a plain count) is blind to
`chesso_engine` through a table **kept** across the corpus, because slot 0 is soon filled by a pawned structure and
every later pawnless row misses and reads what the pass wrote, and red through a **fresh** slot per row, the
first evaluation after `go` and every evaluation under a pawnless root. The in-tree zero-slot cases read it red at the
identity.

### Coverage and the preconditions

- **Coverage rows** (DEC-142), `adocs/data/S102_coverage_rows.cpp`, S121's rule over the family's 24: from the base 124
  rows 10 needs open (the knight cells of own rank 4, 6 and 7 to 8, the no-exchange knights and the flank, both
  halves); `all_test_fens()` closes four in one pair, S083's corpus the other six in three pairs after 6740 rows, the
  constructive fallback unread; every row VALID by python-chess; the program reproduces its block. Over the 132 rows
  the gradient case's non-vacuity holds (smallest from `MOB_MG_BASE` 2.93e-8, over S102's 24 1.79e-7) and the trace's
  both-ways case moves every feature both ways over 2960 positions.
- **The other blocks reproduce**: S121's, S123's, S125's and S101's programs unchanged, each `yes`; S101's DEC-316 pair
  (`S101_gradient_rows.cpp`) `yes`. **S124's program was scoped to its own block** (dated header paragraph in
  `adocs/data/S124_coverage_rows.cpp`, S101's form for S125's): its block now ends at S102's marker, its gradient check
  at `ENDGAME_SCALE_END` and its both-ways check at `TERM_MOPUP`, else it read S102's rows as its own and S102's
  parameters, which its rows do not reach, as flat. Its rule, picks and block unchanged; it reproduces.
- **The gradient case**, "gradient() is the derivative of the error it descends": **8.58509e-7 at parameter 984**, a
  factor of 1.16, unmoved by the rows (S124's 8.60521e-7). Over S102's 1190 to 1213, read by
  `adocs/data/S102_gradient_reading.cpp` with the case's own fixture, labels, K, h and helpers (the test file
  included): every one checked, **worst 3.83531e-7 at 1211, `space_eg[0]`**, smallest |gradient| 1.78897e-7 at 1193,
  `outpost_mg[3]`, against the case's 1e-6 and 1e-12.
- **The factor case's loop end, a test correction (the coordinator's ruling, 2026-11-11).**
  `tests/test_tuner_gradient.cpp` "the endgame factor's gradient is the derivative, chain rule in" ran its two loops
  from `MOP_MG_BASE` to `PARAM_COUNT`, parameters 1171 to 1213, S124's block being last only by order: the
  finite-difference set took S102's middlegame halves, which the product does not reach, and the non-vacuity check
  read red on 1190 and 1199 (`outpost_mg[0]`, `outpost_eg[0]`, |gradient| 0 over S124's endgame rows).
  **Before:** 1171 to 1213, 506 parameters checked, worst 7.23043e-7 at 1202, 2 failed. **After:** 1171 to 1189
  (`ENDGAME_SCALE_END`), 494 checked -- S102's twelve endgame halves still among them through the positional sites --
  worst 7.23043e-7 at 1202, green. One comment line at the site says why. Condition (b): every one of S102's 24
  keeps both checks at equal strength in the gradient case above (non-vacuity over `MOB_MG_BASE` to `PARAM_COUNT`,
  finite differences over all 1214).
- **RED, and not mine to settle: the clamp case** ("the clamp's derivative is exact where it binds"). At `CLAMP_PUSH`
  +40 it reads **1.29173e-6 at 1211, `space_eg[0]`**, past its 1e-6, and `adocs/data/S083_tuner_preconditions.cpp clamp`
  answers **no push from +10 to +200** (fd worst 1.72e-7 at +10, binding on no row, to 2.63e-6). The block itself
  causes it, not the rows: on the 124 rows without S102's block, with S102's parameters, +40 reads 2.8e-6. Two
  parameters, named by the per-parameter reading in `S102_gradient_reading.cpp`: 1211 (`space_eg[0]`, the count, its
  gradient 7.57e-7 at +40, small) and 1213 (`space_eg[2]`, the pieces product, |gradient| 3.36e-4, its coefficient up to
  360 a side, so the central difference's O(h^2) term is large: 5.27e-7 at +40, 1.1e-7 at +10 rising to 2.6e-6 at +110).
  **The derivatives are right:** Richardson's difference at h 0.005 takes 1213 to 1.32e-10 and 1211 to 1.86e-8 at +40.
  Richardson's over every parameter does not answer the rule either: the rounding floor of the tiny-gradient weights
  (141, 546, |gradient| 2e-8 and 8e-9) reads 4.5e-7 to 6.0e-6 under it at every push. The question is below.
- **`ADAGRAD_HOLD_STEP` re-derived 3 -> 2** (DEC-142): `adocs/data/S310_adagrad_step.cpp` on the 136 gauge rows reads
  the onset 6 -> 5 (step 5's worst 7.11e-8, nine reads past 1e-9) and its rule answers 2, exit 2 against the case's 3;
  at 2 `apart` 9.09e-13 at epoch 300, at most 1.48e-12 through 1200, every read of the 98 starts at most 1.09e-11, the
  smallest plain walk 0.1133, 11 times its floor. The case carries 2 with a dated sentence; the script re-run with it
  exits 0 ("the rule picks 2, the case carries 2").
- **The gauge walk** (`S083_tuner_preconditions.cpp walk`, 136 rows): smallest plain shift 0.7778 under Adam and 0.1133
  under AdaGrad at 2, both `material/table rook`, every hold under 1e-14; the floor 0.01 clears.
- **`tools/feature_audit --free outposts,space`** over S083's corpus, read in place (DEC-351's identity rule, read
  early): the trace's identity on every row; **rank exactly 1166 of 1214, nullity 48** -- the 32 dead pawn columns and
  16 dependencies by construction, 0 further -- so up by exactly 24 from S124's local 1142; the span 48 of at most 48
  under the free set; the design check 1.59e-12 and the linearisation check 1.66e-10 (at `space_mg[2]`); every new
  column non-zero. Support: the outpost cells on 2767 (`outpost_eg[3]`, the 7-and-8 cell) to 103878 games, every one
  past DEC-326 (5)'s 1000; space on 133496 to 137971. Collinearity on the tables each overlaps: the outpost cells 0.065
  to 0.537 (the hole the highest), space's count 0.958, the open-files product 0.501, the pieces product 0.763; the
  research pass read the same columns on S122's corpus, every 40th row, within 0.06 of these (the open-files product
  the farthest, 0.553 there).

All of it in `adocs/data/S102_preconditions.txt`.

### Goldens and their scripts

| golden | at this landing | script |
|---|---|---|
| `tests/test_eval_positions.hpp` S102's coverage block | new: 4 pairs after the first 124 rows | `adocs/data/S102_coverage_rows.cpp`, `S102_COVERAGE_DATA` naming S083's corpus |
| S121's, S123's, S125's, S101's and S124's blocks, DEC-316's pair | each reproduces; S124's program scoped (above) | their programs, unchanged but S124's |
| `tests/test_tuner_gradient.cpp` `ADAGRAD_HOLD_STEP` | 3 -> 2 | `adocs/data/S310_adagrad_step.cpp` |
| `tests/test_tuner_gradient.cpp` `CLAMP_PUSH` | **no re-derivation**: +40 kept, the case red | `adocs/data/S083_tuner_preconditions.cpp clamp`, answering nothing |

Precondition floors added (not goldens, each stated at its site): the walk's 10000 positions and 20 a count, the
mirror cases' 20000 positions, 100 a set's edge file and 50 a cell, the zero-slot case's four differing products.

### Gates

The completion command run part by part (`.tuning/s102/gate.sh`, nice 15, builds at `-j6`, `ctest` serial, under
S124's screen's load), so both builds are read though the first is red. Both builds without a warning (`-Werror`).
- **`build`: 58 of 60 pass at their clock.** `test_tuner_gradient` fails **1 of 64824 assertions**, the clamp case
  above (1.29173e-6 at 1211); `test_tuner_gradient_plants_threats` **timed out at its 60 s clock only**, and run
  alone unclocked it passes, 14565 assertions.
- **`build-tune`: 59 of 60 pass at their clock**, the threats plant at 44.6 s; `test_tuner_gradient` fails the same
  1 of 64824.
- `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` clean; `test_clang_format_script` green in both builds.
- `tools/plan_prose_check.py`, each mode alone, exit 0: `--prose` 0 flagged, `--citations` 0 flagged (this file 15
  citations), `--touches` 0 flagged, `--params`, `--gate` agrees.
- `chesso bench` 4707943 in both builds. Tier 2 (DEC-141) does not bind (below, "Unmeasured").

### Docs checked

`DEV_MANUAL.md` updated: the walk paragraph (S102's counts and hand cases), the gradient check's counts (1214) and
S102's readings, the clamp case's 1214, the factor case's 494 and its loop end, the groups (thirty-four, 1214), the
parts and the tie rows, `eval_spread`'s blindness to the family, `truncation_scan` as its identity check, and the
goldens table (S102's block, `ADAGRAD_HOLD_STEP`, `CLAMP_PUSH`). `tools/eval_spread.cpp`'s and
`tools/truncation_scan.cpp`'s headers say the same. `adocs/data/README.md` gains a phase 1 table. `MANUAL.md` read and
unchanged: no option, command or output of the engine moves. `specs.md` is the coordinator's (draft below).

### Draft wording for specs.md, the coordinator's

- The `evaluation` row, after S124's sentence on its landing: "**S102's outposts and space sit in the cheap stage at
  their identity** (DEC-351): twelve linear cells in stage one's positional pair, inside S124's E1 and its one taper,
  no new division, outside the clamp. Outposts, at every evaluation behind a gate on the men their live parts read:
  knights on an outpost -- a square of own rank 4 on d or e or of own ranks 5 to 8 that no enemy pawn can ever attack
  and an own pawn attacks -- by four rank cells, those with no enemy knight and no enemy bishop of the square's
  colour, knights on such a square no own pawn attacks, knights on an outpost of own rank 4 off d and e, bishops on an
  outpost, and own knights a knight's move from an outpost no own man holds, set-wise. Space, from the pawns alone: safe
  squares of files c to f on own ranks 2 to 4 (no own pawn there, no enemy pawn attacking), those behind an own pawn on
  its file twice; the count, the count times open files and the count times own knights to queens. The pawn pass
  computes the count on a miss, its two pawn-only parts in the entry's score, and stores it in `pawn_entry_t` as 12
  less it, so a zero slot reads a pawnless board's true 12; **every field of the entry reads correctly from a zero slot
  under a pawnless key** (DEC-351 (5)). At zero all are in no expression of the search's evaluation (INV-6,
  `adocs/data/S102_inv6.txt`); the trace records each."
- The `absent, evaluation` row: "the tuner carries ... S124's 19 ... and, since S102's landing, S102's 24 -- the
  outposts' nine cells and space's three a half, at zero, in no expression -- making 1214 fitted and 1143 shipped
  (DEC-351; 1190 and 1143 from S124's landing to S102's; ...)".
- The `absent, evaluation model` row: "an evaluation cache, outposts and space" becomes "an evaluation cache.
  Outposts and space are present in the code since S102's landing, at their identity and in no expression (row
  above)"; "S124, S102 and S126" stays until the family's verdict.
- The `evaluation` row's pawn table sentence: "fills a 32-byte `pawn_entry_t` (the flats, ..., each side's file set,
  and since S102 each side's space count, stored as 12 less it)".

### Pre-registered: the screen, a draft (DEC-351's parts and order, S124's form), for the coordinator's ruling

Nothing here is fixed until the coordinator writes the screen's script and this becomes its header; a change after
the first fit is a dated section here and a decision. Every corpus figure is to be re-read on the landed tree.

- **The corpus**: S122's regenerated prepared corpus (`.tuning/s122/prepared/corpus.tsv`, sha256 `04c596de...`,
  DEC-349), the instrument its own held-out qs view (DEC-350 (7)); **K refit at the tree the screen runs on, K at the
  identity beside it** (DEC-352's rule), so after S124's candidate lands.
- **The identity rule before any fit**: `feature_audit --free outposts,space` on that corpus: the trace's identity on
  every row; the local rank exactly the landed tree's own plus 24 (on S083's corpus at this landing 1142 + 24 = 1166
  of 1214, nullity 48), the zero columns the 32 dead pawn squares, the dependencies by construction S134's 7, S121's
  8 and the corner pair and nothing further; the span 48 of at most 48 under the free set; the design and
  linearisation checks under 1e-6; every new column non-zero; each cell's support at DEC-326 (5)'s 1000 games or more
  (the 7-and-8 cell read 3646 on the corpus, 2767 on S083's). Anything else stops the screen for the coordinator.
- **The parts, in order (Q4 (a))**: P1 `--only outpost.knight`, P2 `outpost.exchange`, P3 `outpost.hole`, P4
  `outpost.flank`, P5 `outpost.bishop`, P6 `outpost.reach`, P7 `space.count`, P8 `space.open`, P9 `space.pieces`;
  each fitted with the earlier survivors live (an `--only` list) and every other constant frozen, and paired against
  its predecessor, the landed tree plus the survivors so far, on the held-out qs view.
  - **Kept iff d > m, m = max(1.645 sd(d_s), 2e-6)** over five quarter samples (DEC-331 (6) as DEC-344 (3) and
    DEC-350 apply it).
  - Every fit `--epochs 20000 --report 100 --patience 20` (DEC-345 (1)).
  - Each d read at the fit's weights and again at the integers the header ships (Q6 (a)); a part kept at real weights
    alone stops for the coordinator.
  - No tie: every cell stands on 1000 games or more. The page's single space weight, the tie `space_<half> 2 1 -1`,
    is read beside P9 as a reading and decides nothing (Q3 (c)).
- **The cost**: `S102_phase1_cost.sh`'s sink reads the whole family (+6.25 % `bench`); the survivors' figure needs its
  mask widened to one bit a part, phase 2's to build. It decides nothing; the verdict carries it.
- **The SPRT**: one `{0, 5}` nElo of the survivors, 8+0.08, Hash 16, `books/noob_3moves.epd`, concurrency 12, against
  the landed tree (DEC-259 (b)); DEC-143's worst case 41861 games, 19.84 h at 2110 games an hour, at the midpoint;
  25591 games, 12.13 h, on a bound; the cap 20950 rounds, 41900 games, 19.86 h; S101's abort rule (a time-forfeit rate
  past 1.0 % on either side, a crash or a disconnect, mains power lost, another load on the machine, a banner not the
  pinned one, or 40 h with neither bound); an A/A of 1000 games first if the harness moved; the open DEC-171 findings at
  the run's HEAD named by id.
- **On H0 or no verdict** (the accepts' bisection), in order, each `{0, 5}` against the landed tree, survivors only:
  A outposts at the screen's fit of its last survivor; B space, refit with the outpost weights at zero.
- **Machine hours, inferred and not timed** (the research pass's figures): nine parts about 4 h 15 m typical, 34 h on
  the cap; the identity rule and K minutes; the cost under an hour; the SPRT 12.1 to 19.9 h; H0 adds up to two
  verdicts of 19.9 h.

### Questions for the coordinator

1. **The clamp case's golden, `CLAMP_PUSH`.** *Why:* the case is red at +40 (1.29e-6 at 1211) and its script answers
   no push; the cause is S102's own parameters (above), not the rows, and DEC-142 forbids keeping a golden its script
   does not answer without a ruling. DEC-344 (9) reserves a third recurrence on `test_tuner_gradient`'s bound to the
   owner, and DEC-354 counted the earlier two; whether this is that third is yours to read.
   - *(a)* DEC-316's form: one pair picked by `S124_gradient_rows.cpp`'s clamp-setting rule for 1211. It would take
     1211 down and leave 1213 at 5.27e-7: the case green at +40, but the script's 2e-7 still unmet at every binding
     push, so `CLAMP_PUSH` stays without a re-derivation (a DEC-142 finding). Rows only; no metric moves.
   - *(b)* The case's and the script's finite difference taken at a step scaled to each column's largest coefficient,
     so the products' O(h^2) term falls to the other weights' size. A change of the test's method; not read here.
   - *(c)* Richardson's difference: the products' error falls to 1e-10, but the rounding floor of the tiny-gradient
     weights rises to 4.5e-7 to 6.0e-6 (read above), so the rule as written still answers nothing.
   - *(d)* Escalate to the owner as DEC-344 (9)'s recurrence, the case red meanwhile and every other check green.

   **Recommended (d), with (b) as the option to put to the owner:** (a) does not give the golden a script, (c) does
   not answer the rule, and (b) is the one form that addresses the products' cause without loosening a bound.
2. **The `touches:` line.** *Why:* phase 1 also touches `tools/tuner.cpp`, `tools/mutants/S118_pawn_cache.py`,
   `tests/test_tuner_box.sh`, `DEV_MANUAL.md` and `adocs/data/S124_coverage_rows.cpp`, which the header does not list.
   *(a)* widen it (DEC-348's history kept); *(b)* leave it. The header is yours. **Recommended (a).**

### Findings beyond the step, not fixed

- (a) DEC-354's pending clamp question returns at every family whose columns have large coefficients: any product term
  (S102's two, a future S266 term) puts an O(h^2) term of its coefficient's size into the clamp case at h 0.005. Item
  1 above is this step's instance.
- (b) `adocs/data/S124_coverage_rows.cpp`'s header said its block ends at "a later block's marker" but its code knew
  only its own DEC-316 marker; scoped here (above), since S102's block could not land without it.
- (c) The research pass's sink priced the per-knight loop 0.51 points cheaper; on the landed code it is 0.63 dearer.
  A cost row read on one sink did not transfer to the landed shape; the cause is not investigated.

### Unmeasured, or inferred

- Every fit, every held-out loss, every part's strength: phase 2's.
- Cycles and nps: the cost rows are a sink's instructions under load.
- The search's distribution of the features: no `bench` census was run.
- `tools/gate_extra.sh`: not run. Tier 2 (DEC-141) does not bind -- no `make_move`, `unmake_move`, generator or
  search change, no pruning, reduction or extension rule; under `src/` only `evaluation.cpp`, `evaluation.hpp`,
  `eval_trace.hpp` and `data_structures.hpp`.

## 2026-11-11: phase 1, the fast check's follow-ups

One Opus 5.5 subagent, coordinated; the same worktree and staged diff. The fast check's two low findings and the
`touches:` question, each answered as the coordinator ruled. Nothing fitted, played or timed; every run at nice 15.

- **DEC-356's golden script follows the case's loop end.** `adocs/data/S124_factor_gradient_rows.cpp` `case_check`
  still marked `MOP_MG_BASE` to `PARAM_COUNT` reached, so it read S102's twelve middlegame halves, which the case no
  longer reads. It ends at `ENDGAME_SCALE_END` now, as the case does, with a dated header paragraph; its rule,
  candidates and pick are unchanged. Re-run on this tree: the base, 5715 rows, reads 3.4757e-6 at 726, next
  5.91782e-7 at 739; the rule's TARGET 726, |g| 1.983401e-9, wants 5.950203e-9; **it picks DEC-356's pair**,
  `8/8/8/3r4/8/1k6/8/K3R3 w - - 0 1` and `k3r3/8/1K6/8/3R4/8/8/8 b - - 0 1`, after 157 eligible pairs (candidate 233
  of 11339), |g| 1.295079e-7; the case with it reads **7.23043e-7 at 1202** (|g| 1.662e-9), next 6.27485e-7 at 739;
  "reproduces the landed pair: yes", exit 0, 5955 assertions.
- **The stale figures** corrected by a dated amendment, the old ones kept (DEC-348): the factor case's site comment in
  `tests/test_tuner_gradient.cpp` and `DEV_MANUAL.md`'s factor paragraph and goldens row now say 7.23043e-7 at 1202,
  `outpost_eg[3]`, x1.38, over the same 5717 rows and 494 parameters, 739 next at 6.27485e-7. Both figures from runs:
  the case's own MESSAGE in the gate below, and the script's line above. `adocs/data/README.md`'s row for the script
  says the same.
- **Mutant PT03 keeps its 16 bits.** `tools/mutants/S118_pawn_cache.py` PT03 stored 8 bits of the key since S102 took
  `spare`; it now writes `pawn_hash >> 56` into `white_space_less` and `pawn_hash >> 48` into `black_space_less`, and
  its verifier compares both, the 16 bits `spare` held. Its kill re-read (below, "PT03's kill").
  **Finding for phase 2, not fixed here:** the mutant's fill runs after `pawn_entry_fill()`, so it overwrites the two
  space bytes. While `space.pieces` (P9) is in no expression nothing reads them in the search's build, and the mutant
  dies only by the collision guard; once P9 is live, its fill corrupts every hit's space count and it will die on any
  score test, for a reason that is not its own. Phase 2 moves the tag or retires the row.
- **Discovered: PT08 no longer anchored, re-anchored here (trivial, in scope).** `tools/mutation_check.py`'s
  `validate()` refused the whole of `tools/mutants/S118_pawn_cache.py`: S102 gave `outside_pawn_terms` a sixth
  argument, the outpost and space output, so PT08's anchor on `cheap_score`'s five-argument call occurred 0 times, and
  its new text called the five-argument form. A refused list stops every run of the tool over `tools/mutants`, so
  nothing could be read through it. Its three call strings now pass the sixth `nullptr`; the mutant means what it
  meant. `validate()` over all of `tools/mutants/` then reads OK over 264 mutants; every other file was OK before.
  Its kill re-read beside PT03's (below).
- **`touches:` widened** (the coordinator's ruling on question 2, history kept): `tools/tuner.cpp`,
  `tools/mutants/S118_pawn_cache.py`, `tests/test_tuner_box.sh`, `DEV_MANUAL.md`,
  `adocs/data/S124_coverage_rows.cpp`, `adocs/data/S124_factor_gradient_rows.cpp`.

### PT03's kill, and PT08's

`tools/mutation_check.py`'s `main()` refuses this tree twice over -- it is a staged phase and not a clean commit, and
its fast label is red on the clamp case -- so its own pieces were driven in `main()`'s per-mutant order
(`.tuning/s102/followup/pt03_driver.py`, at nice 15, `-j6`): `load_mutants()` and `validate()` over
`tools/mutants/S118_pawn_cache.py`, `apply_mutant()`, `build()`, `bench()`, `ctest()` with its kill extraction, and
the revert, `git checkout --`, which here restores `src/evaluation.cpp` from the index; its sha256 compared before and
after each mutant. The baseline is the gate's own `build/` ctest log below (59 of 60, the clamp case).

| mutant | bench | fast label | the kill, beyond the baseline |
|---|---|---|---|
| PT03, the verifier 16 bits of the key | 4707943, same | 3 of 60 | `test_evaluation` "a forced collision recomputes and never answers for another structure" (`pawn_slot_holds(*table, pawn_table_other)`, and its `REQUIRE` that the two structures' entries differ), and "a replaced structure takes its shelter with it" -- S118's own two (`adocs/data/S118_mutants.txt`), the collision guard, and nothing else in `test_evaluation` |
| PT08, the outside terms stored in the entry | 5644208, moved | 8 of 60 | `test_evaluation` "the same pawns with other pieces read their own terms" (+35 more), its named kill, beside "every test position reads the same through the table", the zero-slot and shelter cases, and `test_search`, `test_engine`, `test_leaf_walk`, `test_mate_pv`, `test_mate_carry` |

Both reverted with the file's sha256 equal; the rebuilt tree reads bench 4707943 again. `test_clang_format_script`
failed under both mutants and not in the gate: the driver's environment lacked `CLANG_FORMAT_MAJOR=22` (DEC-146), so
the script refused the machine's clang-format 18; an environment line, not a kill, and not counted.

### Gates

The completion command part by part (`.tuning/s102/followup/gate.sh A`, nice 15, builds `-j6`, `ctest` serial, under
the tuner job's load), with `CLANG_FORMAT_MAJOR=22`, before PT08's re-anchoring and this section; the parts those two
move re-run after them (below).
- **`build`: 59 of 60.** `test_tuner_gradient` fails 1 of 64824 assertions, the clamp case, 1.29173e-6 at 1211,
  expected (the owner's question). Its other cases: the gradient case 8.58509e-7 at 984, the factor case 7.23043e-7
  at 1202 of 494 over 5717 rows, the group case 2.9167e-8 at 1222. `test_tuner_gradient_plants_threats` passed inside
  its clock, 45.94 s; no test timed out.
- **`build-tune`: 59 of 60**, the same one assertion; the threats plant 46.44 s.
- `chesso bench` 4707943 in both builds. `./clang-format.sh --check` clean.
- `tools/plan_prose_check.py` exit 0 in its default and in `--citations`, `--gate`, `--params`, `--prose`, `--touches`.
- After PT08's re-anchoring and this section: both builds rebuilt (`build-tune` recompiling a byte-identical
  `src/evaluation.cpp`, its mtime moved by the mutants' reverts), `ctest -L fast -R
  'test_plan|test_mutation_check|test_clang_format'` 7 of 7 in each, bench 4707943 in each, the format check clean,
  and `tools/plan_prose_check.py` exit 0 in all six modes again. No other test reads either file.

## 2026-11-11: option B1, built for the owner's ruling (not landed)

One Opus 5.5 subagent, coordinated; the same worktree, a separate delta on top of the follow-ups above
(`.tuning/coord/S102/S102_phase1_B1_delta.diff`), which lands only on the owner's yes (DEC-344 (9), DEC-356) and is
dropped without trace otherwise. Nothing fitted, played or timed; every run at nice 15.

**The rule, verbatim as `adocs/data/S102_clamp_options.cpp` wrote it on 2026-11-11 before it first ran**
(`adocs/data/S102_clamp_options.txt`, "THE RULES"), implemented as written and not re-tuned:

> OPTION B, the step scaled per column: parameter p's central difference at h_p = h / s_p, h the case's own step, all
> else the case's. D_rp is the derivative of row r's model score (tuner_trace::score(), centipawns, White relative, the
> case's own model) with respect to p at the case's parameters -- for the clamp case at each push, the pushed ones --
> taken as the central difference of that score at 2^-10. Every term of the model is linear, bilinear (the factor) or
> quadratic (the curve) in one parameter between kinks, so that difference is the derivative. For a linear weight
> outside the clamp and the factor D_rp is its trace coefficient times its taper weight, the coefficient the parameter
> takes in the row's score; on a row the clamp binds the clamped block's D_rp is 0, as the score's is.
>   B1  s_p = max(1, the largest |D_rp| over the rows)

The metric, each case's h (0.01, the clamp case's 0.005) and every bound (the cases' 1e-6, the clamp script's 2e-7)
are unchanged.

### Where it is

- `tests/test_tuner_gradient.cpp`: `step_scale()` beside `check_differences()`, which divides each column's h by it.
  Every case that calls it takes it: "gradient() is the derivative of the error it descends", "the endgame factor's
  gradient is the derivative, chain rule in", "the clamp's derivative is exact where it binds" and "a nonlinear
  group's gradient is the derivative of the error". `CLAMP_PUSH` +40 -> +50 by its script. Each site comment gains a
  dated sentence with its reading; the history stays (DEC-348). The scale is read over every fixture row at the case's
  parameters, as the rule says; every caller differences every row.
- `adocs/data/`: the programs that reproduce a case's difference follow it. No program shared a helper with the case
  but the two that include the test file, so the hand copies are edited where they stand: `S083_tuner_preconditions.cpp`
  `check_differences` (the clamp script's clause (3)), `S124_factor_gradient_rows.cpp` `case_check`,
  `S101_gradient_rows.cpp` and `S124_gradient_rows.cpp` `read_target` (the reading printed after a pick, no part of
  either rule). `S102_gradient_reading.cpp` includes the test file and so reads B1; `S102_clamp_options.cpp` does too,
  and only its "reproduction" line calls `check_differences()`: a dated header note in each says what moves, no code
  changes. Each changed program carries a dated header paragraph.
- `DEV_MANUAL.md`: the gradient check's paragraph, the factor paragraph, and the goldens rows for `CLAMP_PUSH`, DEC-356's
  pair and the coverage blocks, each a dated sentence beside what was there. `adocs/data/README.md`: the changed
  programs' rows, and `S102_b1_reading.cpp` and `.txt`. They say "the owner's ruling" with no DEC id: the coordinator
  puts the id in if the owner rules yes.

### What moved, each figure from a run (`adocs/data/S102_b1_reading.txt`)

| golden or figure | before (the follow-ups' tree) | after (with B1) | script |
|---|---|---|---|
| `CLAMP_PUSH` | +40, the case red, the rule answering no push | **+50**: six rows bound, the farthest at 360.4, the nearest other at 225.4, every row 38.29 from the kink, finite differences 1.72e-7; +40 and +70 also meet the rule (every row 2.18 and 13.98 from the kink) | `S083_tuner_preconditions clamp`: exit 2 at the carried +40, exit 0 at +50 |
| the clamp case's worst | 1.29173e-6 at 1211, `space_eg[0]`, at +40, red | **1.72353e-7 at 141**, `psqt_mg[bishop][a7]`, scale 1, at +50, x5.80; at +40 it would read 1.23673e-7 at 1211, scale 13 | the case |
| the gradient case's worst | 8.58509e-7 at 984, x1.16 | **1.44054e-7 at 992**, `passed_king_enemy_mg[1]`, scale 1.75, x6.94 | the case |
| S102's 24 in the gradient case | 3.83531e-7 at 1211 | 1.22447e-8 at 1193; the smallest gradient 1.78897e-7 at 1193, unmoved | `S102_gradient_reading.cpp` |
| the factor case's worst | 7.23043e-7 at 1202, x1.38 | the same, 1202's and 739's scales being 1 | the case |
| the group case's worst | 2.9167e-8 at 1222, x34 | **9.97809e-8 at 1217**, `danger_mg[3]`, scale 37.7, x10.0 | the case |
| DEC-356's pair | `8/8/8/3r4/8/1k6/8/K3R3 w - - 0 1` and its mirror | the same pick, after the same 157 eligible pairs; base 3.4757e-6 at 726, the case with it 7.23043e-7 at 1202, exit 0 | `S124_factor_gradient_rows.cpp` |
| DEC-316's pair as DEC-354 re-picked it | `1r2k2r/R3P2R/8/8/8/8/8/4K3 w k - 1 2` and its mirror | the same pick, after 5 eligible pairs, exit 0; the reading at 984 1.74237e-9 on the base and 1.68158e-9 with the pair | `S101_gradient_rows.cpp` |
| S135's pair | a coverage row since S121 (DEC-347) | the same refusal, exit 1 by its recorded clause; it reads no difference | `S135_gradient_rows.cpp` |
| `S124_gradient_rows.cpp`'s pair | never landed; moot since DEC-354 | the same exit 1 by its own clause, base 996 at +2.155830e-4 against 6.467491e-4 wanted | `S124_gradient_rows.cpp` |
| `ADAGRAD_HOLD_STEP` | 2 | 2, not re-run: its script, `S310_adagrad_step.cpp`, and the gauge walk read no finite difference | -- |

Every pair the tree carries is picked again by its script; no pair moved.

### Power, seen red

- **The in-tree case**, `tests/test_tuner_gradient.cpp` "a planted error in the gradient reads red under the scaled
  step", on the gradient case's fixture and setting: the largest-scale column (1213, `space_eg[2]`, scale 64) and the
  smallest gradient above 1e-12 (141, scale 1) each read green unplanted (2.34508e-9 and 9.61199e-8, the
  precondition) and red with the analytic gradient times 1 + 1e-5 (1.00022e-5 and 1.0096e-5). **Seen red:** with
  `check_differences()` floored at the case's largest |analytic| -- DEC-316's recorded and rejected metric -- 141
  reads 1.15592e-10 planted and the case fails (`CHECK( red.worst >= 1e-6 )`); reverted, sha256 equal.
- **The readings**, `S102_clamp_options.txt`'s form, each the case's whole check run with the planted vector:
  (i) the smallest gradient, (ii) 1213, (iii) the median, e 1e-5 and 1e-4, in the gradient case (141, 1213, 1151) and
  in the clamp case at +40 (141, 1213, 1069) and at +50 (641, 1213, 634): **18 of 18 red at 1e-6**, each planted
  column reading e to within its unplanted error.
- The suite's `test_tuner_gradient_plants_*` are planted-vector recovery cases, fits that never call
  `check_differences()`, so B1 does not reach them; they pass in the gate below.

### Known costs, from the reading and this one

- **B1 does not retire the fixture pairs.** Without DEC-316's pair as DEC-354 re-picked it, the gradient case reads
  2.106e-6 at 1171 under B1, red; without DEC-356's pair the factor case reads 3.476e-6 at 726 under B1 as today,
  red (`S102_clamp_options.txt` section 2). A near-stationary column at scale 1 takes h unchanged.
- **It can read worse on a near-zero-gradient column whose scale is just over 1**, the step shrunk toward the
  cancellation floor with no truncation to remove: `S102_clamp_options.txt` read +10 B1 9.08e-7 at 1025,
  `isolated_file_eg[3]` (scale 1.667, today 4.73e-8 there), and, on the 130 rows, +180 B1 1.31e-6 at 936,
  `pawn_structure_eg[0]` (scale 1.833, today 9.76e-7). The first is in this tree's sweep: +10 reads 9.08e-7 at 1025,
  past 2e-7, a push that binds no row and so fails the rule anyway.
- **The danger-model group case's margin falls x34 -> x10**: 2.9167e-8 at 1222 to 9.97809e-8 at 1217, its inputs'
  scales putting their steps nearer the floor.
- The gradient case's new worst, 992, is itself a column of scale 1.75 (1.44054e-7).

### Unmeasured, or inferred

- B2 (the root mean square) is not built; `S102_clamp_options.txt` reads it as B1 at the pick, worse in the
  gradient and group cases.
- What B1 costs the suite's time: not timed. The scale is a pass over every row per column, about doubling each
  difference's work; every case ran inside its clock under load (the gate below).
- How long it holds: inferred only. A product column of any coefficient size loses its O(h^2) class; the s-1
  rounding floor (141, 641, 546) is every option's and stays the next recurrence's likely seat.
- `S102_clamp_options.cpp` is not re-run under B1: its "today" columns are its own plain step and read what they read.
- `tools/gate_extra.sh` (Debug, sanitizers) not run; the delta touches no `src/` file.

### Gates

The completion command part by part (`.tuning/s102/followup/gate.sh B`, nice 15, builds `-j6`, `ctest` serial), with
`CLANG_FORMAT_MAJOR=22`, on the follow-ups' tree plus this delta, under a load that rose from about 11.5 to about 14.6
during it (other `chesso` processes, not this step's):
- **`build`: 58 of 60 at their clock, the two others by the clock alone.** `test_tuner_gradient` passes, 64965
  assertions: the gradient case 1.44054e-7 at 992, the plant case 1213 and 141 red planted and green clean, the factor
  case 7.23043e-7 at 1202, the clamp case 1.72353e-7 at 141 at +50, the group case 9.97809e-8 at 1217.
  `test_tuner_gradient_plants_pawns` and `_threats` **timed out at their 60 s clock only**; run alone without it, both
  pass, 13350 and 14565 assertions. They are recovery fits that never call `check_differences()`; in the first gate,
  at the lower load, they passed at 32.2 s and 46.4 s.
- **`build-tune`: the same**, 58 of 60 at the clock, the same two timeouts, each passing alone (13350, 14565), and
  `test_tuner_gradient` the same figures, 64965 assertions.
- `chesso bench` 4707943 in both builds; no `src/` file in the delta. `./clang-format.sh --check` clean.
- `tools/plan_prose_check.py` exit 0 in its default and in `--citations`, `--gate`, `--params`, `--prose`, `--touches`.

## 2026-11-13: phase 1 rebased onto `e6ef283` and S341, with B1 (DEC-361)

One Opus 5.5 subagent, coordinated. B1 lands with phase 1 (DEC-361, by the coordinator on the owner's delegation), so
the "not landed" of the section above is history. A fresh worktree, `../chesso-s102p1b`, branch `s102p1b` at
`e6ef283`; S341's landing diff (sha256 `220865a0...`) applied with `--index` first, **base tree `205719ec`**; then
delivery A (`.tuning/coord/S102/S102_phase1_A.diff`, sha256 `1003329c...`) and the B1 delta
(`S102_phase1_B1_delta.diff`, sha256 `2a2556d9...`) by `git apply --3way`. Checked first, in a scratch index: A then
the delta on `42f2aa7` give tree `75567a90`, the old worktree's staged tree, so the two files are the delivery. Staged,
not committed; `../chesso-s102p1` untouched. Nothing fitted, played or timed: builds, `ctest` and node-counted scripts.

### Conflicts, and how each was resolved

| file, place | S341's side | S102's side | resolved |
|---|---|---|---|
| `tests/test_tuner_gradient.cpp`, the factor case's comment | the population drawn by the tree's own shuffle, DEC-356's pair red there, the rule's two pairs, 8.30801e-7 at 435 over 5721 rows | A: the loops end at `ENDGAME_SCALE_END`, 7.23043e-7 at 1202 over 5717 rows; the delta: the same under B1 | S341's text whole, then one S102 sentence with this tree's reading (below) and the old one kept as history |
| `DEV_MANUAL.md`, the factor paragraph | the same | the same | the same way |
| `DEV_MANUAL.md`, the goldens table | the factor row: two pairs since S341 | A: a dated clause on the `CLAMP_PUSH` and `ADAGRAD_HOLD_STEP` rows (adjacent, so in the hunk) and on the factor row; the delta: `CLAMP_PUSH` +50 and the factor row again | the two rows S341 left alone take S102's text; the factor row is S341's with S102's re-derivation first, newest first as the table's other rows run |
| `adocs/data/README.md`, the `S124_factor_gradient_rows.cpp` row | the two pairs, the clang line | the reached set, then B1 | S341's row with S102's clause rewritten to this tree's reading |

Merged clean and read for sense, not taken on trust: `adocs/data/S124_factor_gradient_rows.cpp` carries S341's dated
section and clang line, A's reached set and B1's step, in disjoint places; `src/evaluation.cpp` carries S340's two
`[[maybe_unused]]` and S102's code in disjoint hunks; `tests/test_endgame_positions.hpp` is S341's alone, A and B1
never touched it. S102's own pair-picking programs (`S101_gradient_rows.cpp`, `S124_gradient_rows.cpp`,
`S083_tuner_preconditions.cpp`, the coverage programs) are untouched by S341.

**DEC-361 written where the delta left "the owner's ruling"**: `DEV_MANUAL.md` (the gradient check's paragraph, the
`CLAMP_PUSH` row), `tests/test_tuner_gradient.cpp` (`check_differences()`' comment, the gradient case's, the clamp
case's), the B1 paragraph of `S083_tuner_preconditions.cpp`, `S101_gradient_rows.cpp`, `S124_gradient_rows.cpp`,
`S124_factor_gradient_rows.cpp` and `S102_gradient_reading.cpp`, `S102_clamp_options.cpp`'s "if it lands" (with a
sentence that its section 2 read libstdc++'s draw), and `adocs/data/README.md`'s `S102_b1_reading.cpp` row.
`S102_b1_reading.cpp` and its `.txt` keep "for the owner's ruling": that is what they were, and this file says what
the ruling was. **`adocs/data/README.md` gains the two rows for `S102_clamp_options.cpp` and `.txt`**, the debt
`git show a68d02b9:adocs/status.md` named, a row for `S102_rebase_goldens.txt`, and a dated sentence on the phase 1 table's own heading.

### Every golden, old against new, each by its own script (DEC-142)

Old: the B1 tree of 2026-11-11 (`42f2aa7`, A and the delta staged; `S102_b1_reading.txt`, `S102_preconditions.txt`).
New: this tree. Every script built by its own header's line against `build/`'s trace library and run from the root;
the whole output of each, with its exit status, in `adocs/data/S102_rebase_goldens.txt`.

| golden | old | new | script, exit |
|---|---|---|---|
| `factor_gradient_rows` (DEC-356, as DEC-359 re-picked it) | DEC-356's pair, `8/8/8/3r4/8/1k6/8/K3R3 w` and its mirror, after 157 eligible pairs; the case 7.23043e-7 at 1202 over 5717 rows (libstdc++'s draw) | **S341's two pairs again**: `1Q6/7k/7b/8/8/8/K7/8 w` and its mirror (TARGET 646, base 8.52919e-6, after 303 eligible pairs, candidate 452 of 11436), then `8/6k1/8/1b3K2/2Q5/8/8/8 w` and its mirror (TARGET 679, 1.3848e-6, after 4 more, candidate 464); the case 8.30801e-7 at 435 over 5721 rows, 636 next at 3.76149e-7; S341's own lines, line for line. Built by clang++-22 with libc++ against `build-clang`'s trace library, as its header says, its output is the g++ run's line for line | `S124_factor_gradient_rows.cpp`, exit 0, "reproduces the landed pair: yes" |
| DEC-316's pair as DEC-354 re-picked it | candidate 5, `1r2k2r/R3P2R/8/8/8/8/8/4K3 w k - 1 2` and its mirror, after 5 eligible pairs; 984 at 1.74237e-9 on the base, 1.68158e-9 with the pair | the same, line for line | `S101_gradient_rows.cpp`, exit 0 |
| `CLAMP_PUSH` | +50: six rows bound, the farthest at 360.4, the nearest other at 225.4, every row 38.29 from the kink, finite differences 1.72e-7 | the same sweep line for line; "the rule picks +50 ...; the case carries +50" | `S083_tuner_preconditions clamp`, exit 0 |
| S102's coverage block | 4 pairs after the first 124 rows, reproduces | the same, line for line | `S102_coverage_rows.cpp`, exit 0 |
| S121's, S123's, S125's, S101's and S124's blocks | each reproduces | each the same, line for line | their programs, each exit 0 |
| S135's pair (a coverage row since S121, DEC-347) | the recorded refusal | the same | `S135_gradient_rows.cpp`, exit 1 by its recorded clause |
| `S124_gradient_rows.cpp`'s pair (moot since DEC-354) | exit 1 by its own clause, 996 at +2.155830e-4 against 6.467491e-4 wanted | the same | `S124_gradient_rows.cpp`, exit 1 |
| `ADAGRAD_HOLD_STEP` | 2: the onset 5, `apart` 9.09e-13 at epoch 300, every read of the family at most 1.09e-11, the smallest plain walk 0.1133 | the same, line for line (the old run's text was the case's fixture, which S341 does not touch) | `S310_adagrad_step.cpp`, exit 0, "the rule picks 2, the case carries 2" |
| the gauge walk | `S083_tuner_preconditions walk` at 2 | the same, line for line | exit 0 |
| the mutant list's anchors, PT08's among them | `validate()` OK over 264 mutants (PT08 re-anchored on 2026-11-11) | `test_mutant_anchors` (S338, new since) green, 4 tests; `validate()` OK over all 264 against this tree; no anchor needed moving | `tests/test_mutation_check.py MutantAnchorsTest` |
| the counts against the walk and the trace | 0 rows differ in 6226944 + 1015332 + 1015607 + 988086 | the same, every share line for line, the four files' sha256 the old run's | `S102_count_check.cpp`, exit 0, `S102-COUNTS-OK` |

A reading the population moves, no golden: `S102_gradient_reading.cpp`'s "factor case over the block" -- S102's 24
over the endgame rows, a reading of its own and not the case's loop, which reads S102's twelve endgame halves only
through the positional sites -- finds 6 of 24 at |gradient| 0 on S341's 5721 rows (1190, 1191, 1196, 1199, 1200, 1205:
the own-rank-4, rank-5 and flank knight cells, both halves), where it found 2 (1190, 1199) on the old 5717, and its
worst over the block 1.19635e-7 at 1193 where it read 7.23043e-7 at 1202. The case's non-vacuity runs over S124's
block alone since phase 1, and its finite differences compare a zero pair absolutely, so the case is green; S102's 24
are the main case's to hold, on its fixture, which S341 does not move: the same program reads it over the block as
before, worst 1.22447e-8 at 1193, the smallest gradient 1.78897e-7 at 1193.

### B1's readings, old against new

| reading | old (2026-11-11) | new (this tree) | from |
|---|---|---|---|
| the gradient case | 1.44054e-7 at 992, `passed_king_enemy_mg[1]`, scale 1.75, x6.94 | the same | the case's MESSAGE; `S102_b1_reading` section 1 |
| the plant case | 1213 (scale 64, gradient 2.43708e-4) 2.34508e-9 clean, 1.00022e-5 planted; 141 (scale 1) 9.61199e-8 clean, 1.0096e-5 planted | the same | the case's MESSAGE |
| the factor case | 7.23043e-7 at 1202 over 5717 rows, x1.38, the five worst at scale 1 | **8.30801e-7 at 435** over 5721 rows, x1.20; its five worst (435, 636, 567, 543, 642) each at scale 1, so B1 moves none of them | the case's MESSAGE; `S102_b1_reading` |
| the clamp case at +50 | 1.72353e-7 at 141, scale 1, x5.80, six rows bound | the same | the case; `S102_b1_reading` |
| the clamp case at +40 (a reading) | 1.23673e-7 at 1211, scale 13 | the same | `S102_b1_reading` |
| the group case | 9.97809e-8 at 1217, `danger_mg[3]`, scale 37.7, x10.0 | the same | the case; `S102_b1_reading` |
| the planted errors, 1e-5 and 1e-4 at the smallest gradient, 1213 and the median, in the gradient case and the clamp case at +40 and +50 | 18 of 18 red at 1e-6 | **18 of 18 red**, every line the same | `S102_b1_reading` section 2 |

Every line of `S102_b1_reading`'s output but the factor case's six is the old run's; its assertions 18313 -> 18317,
the factor case's four rows more. The suite's time under B1 is still not timed (DEC-361's consequence).

### INV-6

`chesso bench` **4707943** in `build/` and in `build-tune/`, and in the base: `e6ef283`'s `src/` by `git archive`,
built Release in a scratch directory (S341 touches no `src/` file). `tools/search_bench.py` against that base, node
counts and best moves identical at both depths: depth 9 c3d5 25473 / e2a6 127664 / d7c8q 34197, depth 12 c3d5 94541 /
e2a6 353715 / d7c8r 409231, the figures 2026-11-11 read against `42f2aa7`. `adocs/data/S102_objdiff.py` over the base's
and this tree's `evaluation.cpp.o`: exit 0, every function the search reaches identical once the padding is dropped,
S340's two `[[maybe_unused]]` moving nothing. All of it in `S102_rebase_goldens.txt` section 13. The commit ends
`No functional change`.

### Docs checked

`DEV_MANUAL.md` changed: the factor paragraph and the factor goldens row carry this tree's reading (S341's text kept
whole, S102's sentence after it, the libstdc++ reading as history); the coverage, `CLAMP_PUSH` and
`ADAGRAD_HOLD_STEP` rows each gain a dated clause that the landing re-ran their scripts, line for line the same;
DEC-361 in the gradient check's paragraph and the `CLAMP_PUSH` row. `adocs/data/README.md` changed as above.
`MANUAL.md` read and unchanged: no option, command or output of the engine moves. No write in the root `README.md`.
`specs.md` is the coordinator's; the draft wording of 2026-11-11 above still holds, nothing in the rebase moving it
(`specs.md` states no step for the gradient check, so B1 asks no wording there).

### What phase 2, the screen, needs, read and not run

- **No script exists yet.** The pre-registration of 2026-11-11 above is a draft "until the coordinator writes the
  screen's script and this becomes its header"; there is no `adocs/data/S102_screen.sh` or `.py`. S124's
  (`adocs/data/S124_screen.sh`, `.py`) is the form the draft names.
- **It freezes its tools at a commit (inferred from S124's form):** S124's script refuses to run when a file it builds
  or runs differs from `HEAD`, freezes its binaries with the `HEAD` they were built from and requires every fit's
  header to name it; so no commit lands while the screen runs, and phase 1 must be committed before it starts.
- **Hours, the step file's own figures (the research pass's, inferred, never timed):** nine parts about 4 h 15 m
  typical, 34 h on the cap; the identity rule and K minutes; the cost under an hour; then the SPRT 12.1 to 19.9 h, and
  on H0 up to two more verdicts of 19.9 h each.
- **The plan changed under this rebase (2026-12-01, DEC-366, DEC-367):** this landing is phase 1 only, S102's
  columns at zero weight with DEC-361's step. S102's screen is no longer next: it waits on S267's reading of the mark
  (DEC-366) and on the refit, S126 then S127, and follows only as DEC-366's outcome says (at or past the mark it moves
  to the reserve). S126's research pass names S102's columns among the parameters it may free, so the refit may fit
  them before any screen does. DEC-367 adds a clause the draft below lacks: a tail step's pre-registration states the
  smallest effect its run can resolve beside the effect this file forecasts.
- **Stale in the draft since 2026-11-11:**
  1. "K refit at the tree the screen runs on ... so after S124's candidate lands": S124 closed at part B's H0 with its
     family at its identity (DEC-364), so no S124 candidate lands. The screen's tree is the one after S126 and S127,
     whose refit moves every constant: K, the identity rule's expected local rank (1142 + 24 on S083's corpus, read
     with S124 at identity), its dependencies and every corpus figure are re-read there, as the draft already says of
     the corpus figures.
  2. (Written 2026-11-13: if part B read H1 it would land a tree built without B1, and whichever landed second would
     re-derive the goldens under B1.) It does not arise: part B read H0 and nothing of S124 lands in `src/` or `tests/`.
  3. The SPRT's abort rule predates DEC-362: a stop on the owner's command is now resumable under DEC-362's
     conditions, and the workstation is off by day, so a run up to the cap's 19.86 h needs the pre-registration to
     say whether it adopts DEC-362, before the first game.
  4. S341's population and B1 move no figure of the screen: the screen fits with the tuner and reads held-out loss,
     and neither reads a finite difference or the endgame fixture. B1's cost to the suite's time is still untimed.
  5. Before P9 (`space.pieces`) can be live in a mutation run, mutant PT03's fill, which overwrites the two space
     bytes, is moved or retired (the follow-ups' finding above); not before the screen, which runs no mutant.

### Resumed 2026-12-01, and the landing's base

Stopped 2026-11-13 07:18 on the coordinator's `NO_COMPILE` (a match), the debug stage of `tools/gate_extra.sh` killed
mid-`ctest` and nothing of it read; resumed 2026-12-01. `STAGES=clang tools/gate_extra.sh` built `build-clang`, and
`S124_factor_gradient_rows.cpp` built by clang++-22 with libc++ against its trace library, as the program's header
says, prints the g++ run's output line for line (`S102_rebase_goldens.txt` section 1b): the two compilers agree.
`achesso` moved to `d10092f` meanwhile: `2e25582` landed S341 as the diff this tree was built on, and `390a043` and
`d10092f` are documents; `d10092f`'s `src/`, `tests/` and `tools/` are the base tree's byte for byte, and its
`adocs/data/README.md` differs by S124's seven rows. The staged diff against the base applies to `d10092f` without a
conflict, and the landing is that tree, staged on `d10092f` (`git merge --ff-only` after the diff was saved and the
index cleared; the diff then applied with `--index`).

### Gates, on the landing's staged tree (`d10092f` plus this diff; tree `5a0bb52d` before this subsection)

`export CLANG_FORMAT_MAJOR=22` throughout; builds at `-j8`, `JOBS=8` for `tools/gate_extra.sh`. Another agent ran
its own suites in other trees meanwhile (load 5 to 7 on twelve threads).
- The completion command, part by part (`.tuning/s102b/completion.sh`): `build/` 61 of 61, `build-tune/` 61 of 61,
  `./clang-format.sh --check` exit 0; `chesso bench` 4707943 in both. `test_tuner_gradient`'s main entry passed in
  3.53 s and 3.40 s on ctest's clock, under that load: a clock reading, not a measurement of B1's cost.
- `STAGES="prose citations debug sanitize clang" tools/gate_extra.sh`: prose ok, citations ok (this file 16 code
  citations, 0 flagged), debug ok (6 of 6, 434 s), sanitize ok (61 of 61; the sanitizer's bench 4707943, the
  Release build's 4707943; 1161 s); **clang exit 8**: in `build-clang` `test_tuner_gradient_plants_threats` timed out
  at its 60 s clock, 60 of 61, and `build-clang-tune` 61 of 61; the marker `GATE-EXTRA-FAILED: clang`. That entry is a
  planted-vector recovery fit, which never calls `check_differences()`, so B1 does not reach it, and the code is the
  same byte for byte as the clang run of the same day that read it at 21.07 s. Run alone in `build-clang` under the
  same load it passed in 23.17 s; `STAGES=clang tools/gate_extra.sh` again: **`GATE-EXTRA-DONE 1 stages 429 s`**, 61
  of 61 in both clang directories, the threats entry at 25.89 s and 24.08 s. Read as the clock under another agent's
  load (the DEC-052 class), recorded and not hidden; the test is unchanged.
- The earlier clang stage of the day, on the base-tree staging with identical `src/`, `tests/` and `tools/`:
  `GATE-EXTRA-DONE 1 stages 465 s`, 61 of 61 in both.
- `tools/gate.sh --message` with the draft commit message runs last, on the staged tree with this subsection in it;
  its reading is in the handover to the coordinator and not here, since writing it here would change the tree it read.
