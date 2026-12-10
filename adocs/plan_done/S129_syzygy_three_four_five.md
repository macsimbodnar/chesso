id:         S129
goal:       three, four and five man tablebase probing, written from the format description
accepts:    written from the published format description and **not** derived from any existing prober, which is a large part of what this step costs (DEC-016, DEC-084); win-draw-loss probed in the search under a piece-count and depth bound, distance-to-zero at the root; **the five-valued result is honoured** -- cursed wins and blessed losses are not collapsed into win and loss, which is a real bug that throws away won games; SyzygyPath is a UCI option, because the rating list supplies the files rather than the engine; the SPRT that measures it is run with **adjudication off**, since adjudication is what makes tablebases look worthless in a normal harness run; a verdict of zero is recorded as zero
touches:    src/, MANUAL.md
excludes:   six and seven man, which are 149 GB and 17 TB
decisions:  DEC-016, DEC-084, DEC-258, DEC-143, DEC-365, DEC-368
closes:
blocks:
paused_by:
done:      2026-12-10, retired by the owner's decision (DEC-417) in favour of S431, no code lands: S345 found no independent description of the Syzygy format, the condition DEC-258 kept this step on, and the owner chose route (A), three- and four-man tables from the engine's own retrograde generator. The bishop-and-knight term carried with this step goes with S431, which would subsume it. `DEV_MANUAL.md` and `MANUAL.md` checked, no change.

## Confirmed 2026-10-08, DEC-258

The owner kept this route: an own prober, written from a format description,
near the end of the order. Its first act is the feasibility check -- whether an
independent description of the compressed format exists that is enough to
implement from without reading a prober. If none does, the step stops and is
retired by a decision; Fathom (MIT) would need an explicit exception to the
COPYING rule and DEPS approval, which the owner did not give.

## Amended 2026-12-01, DEC-365 and S345: the feasibility check is S345's, and what DEC-365 adds

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten.

- **The first act moved.** The feasibility check above is S345's accepts (1): whether a description of the
  three-to-five-man compressed format exists that is independent of any engine's or prober's source and whose
  licence consents, each source named and read, with "retire", "keep" or "keep as a different step" put to the
  coordinator. This step is kept or retired on that answer (`plan.md`'s Open entry; `2026-12-01_plan_adversarial-F12`),
  S345 may write into this file, and the step sits behind S345 in the Open list. A retirement is still a decision,
  as the section above says.
- **DEC-365** (2026-12-01): mop-up stays at zero, and the conversions it was built for are "the ones a tablebase
  answers exactly (S129)"; lone-king conversions stay weak wherever nobody adjudicates and no tablebase plays. That
  adds a use and no figure: the three-to-five-man worth is still unmeasured, as the section below says.
- **Adjudication off is a harness change.** The accepts' SPRT "with adjudication off" owes DEC-143's fixed-rounds
  A/A of 1000 games before its verdict; DEC-365 priced a resignation-off SPRT for mop-up at "up to 20 h and an A/A".
  The rule predates this file's last amendment; `2026-12-01_plan_adversarial-F12` is where it was found missing here.
- **DEC-368 on an H0: not settled by its text.** DEC-368 gives "a search feature whose SPRT reads H0 or no verdict"
  the fixed 1000-pair estimate at 32+0.32, Hash 64, before its step closes. The accepts probe win-draw-loss "in the
  search" and distance-to-zero at the root, so the probe sits in the search; but DEC-368 neither defines a search
  feature nor names tablebases, and it says nothing of adjudication, while this step's SPRT must run with it off.
  Whether the estimate is owed here, and whether it plays with adjudication off, is not ruled; S344 reported it to
  the coordinator rather than deciding it.

## Last, and optional, and the reason is the licence rather than the Elo

The rating list does allow four, five and six man tablebases. The published
gain for a hand-crafted engine of roughly this class is about **13 Elo**, and
one report of the standard route calls it "two thousand lines of foreign code
that I don't understand" for "a mere 5 Elo gain at TCEC". **Sourced
2026-09-13**, after S186's fast check, where the 2026-09-04 literature check
had found nothing: it is **Morgan Houppin**, Stash's author, on the CCC forum,
2021-03-25, explaining why Stash carries no Syzygy probing code
(https://talkchess.com/forum3/viewtopic.php?f=2&t=76927#p888045), quoted at
CPW *Syzygy Bases* footnote 32
(https://www.chessprogramming.org/Syzygy_Bases). Forum post only (DEC-016).
**The quotation as this file used to give it was a splice**: the original runs
the two clauses either side of a passage about the motivation to learn the
file format and the further code needed to read it, and the "5 Elo" is stated
of TCEC conditions. Two things follow for this step. The speaker is refusing
the *licence-and-foreign-code* trade, which is this step's own argument and
now has a name behind it; and his 5 is a figure for probing code in general
at TCEC, not a three-to-five-men figure, so it joins the 13 and the 25 below
as a number measured on a set this step excludes.

**And the 13 is a six-men figure, which this step is not.** Corrected by S185
on 2026-09-11 (2026-09-04_plan_review-F06, row A29). Both endpoints the plan
quotes for this group are six-men: CPW *Syzygy Bases*
(https://www.chessprogramming.org/Syzygy_Bases) gives Stockfish 10dev
classical, 10+0.1, all WDL in RAM, **+13** at six men -- and +2.7 for
Stockfish 15 with a network -- and the "about 25" is Topple at six men
(https://www.talkchess.com/forum3/viewtopic.php?t=70110, konsolas, 2019-03-05).
**This step is three to five men.** The only three-man figure found anywhere is
in that same thread: Minic with three-man tablebases, **0 Elo**. So the ratio
argued below is the optimistic reading of a figure measured on a set this step
excludes, and nothing in the record says what three to five men is worth to an
engine of this class.

Chesso cannot take that route in any case. The universal reference prober is
exactly the kind of thing DEC-016 forbids, so this is a from-scratch
implementation of a compressed table format for a gain that is **13 Elo at six
men and unmeasured at five**. That ratio is the worst on the plan, which
is why it sits at the end and is marked optional rather than dropped: it is
real Elo, it is allowed, and it is the last thing to reach for. If the
three-to-five figure ever comes back near Minic's zero, dropping the step is
the honest outcome and it is a decision, not a tidy-up.

## Carried to phase three, 2026-12-04, DEC-392 (2) and DEC-394

The owner's ruling: S345, the documents-only feasibility check, runs now; this step is carried to phase three
whatever S345 reads, and S345 writes its answer ("retire", "keep" or "keep as a different step") into this file for
then. The release notes state the conversion rates the engine still has in the endings this step answers -- bishop
and knight, queen against rook, rook and pawn against rook (DEC-381 (3)) -- as a known limitation (S390). Carried
with it and not ruled: a hand-written bishop-and-knight term from a published description, with a direct guard test
and a non-regression SPRT in S369's form (the triage's option (d) of 2026-12-02). It was not put to the owner on
2026-12-04 (DEC-392 (2)) and is asked beside this step when phase three takes it up.

## Read 2026-12-06 by S345 (1): no independent description exists; proposed "keep as a different step"

Written by S345 (`2026-12-01_plan_adversarial-F12`). No `accepts:` line is rewritten. The reading, every source
opened and every source declined with its reason, the test applied and the exposure log are
`adocs/data/S345_tablebase_sources.md`. The decision is the owner's; this step is carried to phase three whatever it
says (DEC-392 (2)). Round two of the same day, after S345's fast check, added four sources (two more of the
designer's threads read, R15 and R16; two declined) and reclassified two; the answer did not move.

- **The answer: no.** No description of the three-to-five-man compressed format exists that is independent of a
  generator's or prober's source and complete enough to write a prober from. The test: the author learned the format
  by designing it or from the files, not from source (T1); prose, not a walk through the source in its own
  identifiers (T2); readable and implementable (T3); completeness judged apart (T4). The designer's own prose
  (forum posts of 2013 to 2020, the generator's README) and the Chess Programming Wiki pass T1 to T3 and describe the
  design only: two files, the five-valued WDL50+ and one-sided DTZ50+, 64-byte blocks, a Re-Pair variant, don't-care
  values and capture resolution, per-table index orderings. None gives the header, the index function, the block
  tables, the DTZ map or the exact capture rule, and the compression's serialisation is given only in outline (the
  designer's 2018 posts: the pair tree's entry width, a length byte a symbol, canonical code lengths stored as
  counts; not their byte order or where they sit). The one first-hand text that
  reaches the layout, the designer's two posts of 2022-10-15 and 10-16, is written in his source's identifiers with
  code fragments and fails T2; it was not read. A Stack Exchange answer of 2018 says in its first sentence that it is
  "based on the probing code, the generator" and fails T1; not read.
- **So the step as written stops**, as this file's 2026-10-08 section requires, and its retirement is a decision.
- **Proposed instead, "keep as a different step": an own retrograde generator for three and four men, inside the
  engine.** Its tables are the project's own data (DEC-016), it needs no supplied file, so it also plays where no
  tablebase is supplied (DEC-365), and its algorithm has an independent literature (Thompson 1986; Wu and Beal
  2001-2002). Of the three endings DEC-381 (3) leaves to this step, bishop and knight against king and queen against
  rook have four men and rook and pawn against rook five; the rook and two bishops against a bare king that its
  context also lists have three and four.
  The 35 three- and four-man tables hold 160 million positions both sides, 38 MiB at 2 bits (arithmetic,
  `adocs/data/S345_table_sizes.py`); all five-man tables 33 billion, which needs a file format of the project's own.
  Unmeasured: generation time, the rating list's view of engine-computed tables, and the distance metric conversion
  within the fifty-move rule needs (DTZ50, or the simpler DTM). The hand-written bishop-and-knight term carried with
  this step would be subsumed by a four-man table.
- **The other options**, for the owner's ruling: keep the Syzygy route by admitting the designer's 2022 posts and
  recovering what they leave open from the freely redistributable files with another engine's binary as the oracle
  (cost unknown and large); Fathom (refused, DEC-258 (9)); retire outright, the conversion rates staying a stated
  limitation (S390).
- **The step route (A) would file**, its goal, accepts and excludes: `adocs/data/S345_tablebase_sources.md`, the
  section "Proposed step, pending the owner's route". It is filed only if the owner rules (A).
