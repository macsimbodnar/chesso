id:         S343
goal:       the owner holds a costed proposal for what follows the 3000 mark -- the project's own network first, parallel search and phase two beside it -- so the phase decision is taken on figures and not on a 45-line sketch
accepts:    (1) one document, `adocs/past_the_mark_proposal.md`, documents only: nothing under `src/`, `tests/` or `tools/` moves and nothing is un-parked; (2) for the network (S029): the candidate architectures from published descriptions, each with what it needs of `make_move`'s three hooks and the per-ply accumulator; the corpus it needs, as a range with its source, priced from this machine's measured datagen rate (S082's stamp) at two node budgets, with DEC-349's label rule and DEC-016's provenance rule stated as constraints; the trainer the project would build (DEC-015: the agent builds it and states the run, the owner runs it), what it needs of the workstation's GPU, and how long one run is expected to take, each figure sourced or marked a guess; inference cost against the present evaluation's measured share of nodes per second; the acceptance run and its bounds; what becomes of the hand-crafted evaluation, its tuner, its goldens and the steps still open against it; (3) for parallel search: where Lazy SMP sits against DEC-175, what it costs and what the 1CPU list entry does and does not reward; (4) for the goal: the distance from the mark to the top of the list on the repository's own readings (`adocs/specs.md`, `adocs/data/S264_anchors.md`), and what sequence of steps the proposal recommends with machine-hours and calendar time at the observed rate and at 18 hours a day; (5) every option is put in DEC-265's form, what forced it, what each answer implies, costs, risks and leaves unmeasured, and the recommendation; (6) the proposal cites no other engine's code, table or data, and names the licence of every source it describes (DEC-104, DEC-221)
touches:    adocs/past_the_mark_proposal.md, adocs/plan.md, adocs/status.md
excludes:   un-parking S029 or any decision DEC-054, DEC-175 and DEC-179 reserve to the owner; any code; any training or datagen run; any machine time
decisions:  DEC-054, DEC-104, DEC-015, DEC-041, DEC-016, DEC-175, DEC-179, DEC-221, DEC-265, DEC-349, DEC-366, DEC-370, DEC-371, DEC-372
closes:     2026-12-01_plan_adversarial-F03
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator
done:       2026-12-01, documents only: `adocs/past_the_mark_proposal.md` and this file, with the fast check's eight findings fixed (the afternoon section); accepts (1) to (6) re-checked after the fixes; `tools/plan_prose_check.py` --citations, --touches and --prose flag nothing over both files; no build, no test suite, no binary, no machine time, by the step's own excludes; completes when the coordinator lands it

## Why

`2026-12-01_plan_adversarial-F03`: the plan's only target is the 3000 mark, the goal is the top of the list, and
nothing exists for the distance between them. S029 is 45 lines, unedited since 2026-08-13: an architecture and a
provenance rule, no corpus size, node budget, trainer design or acceptance. Parallel search has no step (DEC-175)
and phase two "has no steps yet". DEC-366 reads the mark at S124's close, and its outcome (a) puts the phase
question to the owner "with S343's costed proposal". The step with the longest lead time on the plan is the one
with the least written down.

## Shape

One Opus subagent, agent-only, no run, beside whatever holds the machine (DEC-260). It decides nothing: DEC-054,
DEC-175 and DEC-179 are the owner's and stay as they are until the owner rules.

## 2026-12-01: what was written, and how each accept is met

Written in the worktree `../chesso-s343` (branch `s343` at `81db9a3`) while S267's gauntlet held the machine: no build,
no project binary, no test, no run. File reads, `git` read commands, `df`, and text tools over two local files: S122's
corpus log (`.tuning/s122/corpus/generate.log`) for the measured datagen rate, and the CCRL list S267's preflight
fetched (`.tuning/coord/S267/check_gauntlet_20261201_025221/ccrl_check.html`, computed 2026-11-28) for the distance to
the top and the 1CPU against 4CPU and 8CPU pairs. Published sources fetched on the day: CPW *NNUE* and *Lazy SMP*,
`bullet`'s README, `docs/1-basics.md` and `LICENSE`, Leorik's 3.0 release note, PyTorch's `LICENSE`, and a search on
PyTorch's Blackwell support; nothing that names this project went into any request.

- **(1)** One document, `adocs/past_the_mark_proposal.md`. Nothing under `src/`, `tests/` or `tools/`; nothing
  un-parked; `plan.md` and `status.md` are the coordinator's and are not touched here.
- **(2)** The network, section 3: three candidates (Net 0, a pipeline check trained on S122's existing 18.8 M rows;
  Net A, the first measured; Net B, the larger one), each with what it needs of the three primitives and the per-ply
  accumulator (3.1, 3.2); the corpus as a range with its sources, priced at 100000 nodes from S122's measured run
  (0.94 M rows an hour) and at 5000 nodes by extrapolation (12 to 19 M), with DEC-349's label rule, DEC-016's
  provenance rule, the filter, the disk and F06's defect (3.4); the trainer's four options with their dependencies,
  the GPU and guessed run times (3.5); inference against the present evaluation, whose share of the clock the tree
  does not measure (3.3); the acceptance run and what a loss means and costs (3.6); the hand-crafted evaluation, its
  constants, the tuner, the goldens, S102, S266, S133, S126 and S127 (3.7).
- **(3)** Parallel search, section 4: DEC-175's placement, the build and measurement cost, and what the 1CPU entry
  does and does not reward, with the day's list pairs.
- **(4)** The distance (sections 2 and 5): about 790 points to the 1CPU top; the sequence (section 6) priced in
  machine-hours and in days at 3 and at 18 hours a day.
- **(5)** Nine choices in DEC-265's form, section 7, the phase transition first (ten after the fast check, below).
- **(6)** No other engine's code, table, data, weights or tuned constant; every source with its licence, section 10.

`done:` was left for the coordinator; it is written after the fast check, below.

## 2026-12-01, afternoon: the fast check, and what changed

The coordinator's fast check over this morning's diff found eight things. Each was verified against the record
before any change; all were real. Fixed in the same worktree, documents only: no build, no binary, no run, no
request outside the machine. Read after S267 closed: DEC-370 to DEC-372 in the main tree, S122's `generate.log`,
`df -h`.

- **High, an agent would train a network.** Section 6 step 4 put "Net 0 on S122's rows" in the agent lane, its
  order paragraph had Net 0 prove the chain "for zero machine-hours", and two section 9 rows were runs with no owner
  ("the trainer's smoke", "Net 0's held-out loss", both "minutes of GPU"); 3.1 and 3.4 spoke of a "trainer smoke".
  Now: 3.5 says every training run is the owner's, Net 0's included, and that the trainer's own unit tests on
  synthetic rows (no corpus, nothing that could ship) are all the training the agent runs; step 4's lane ends at
  "Net 0's run stated"; a new step 5 is Net 0 trained by the owner, so the later steps are renumbered 6 to 12 and
  every reference with them; 3.1, 3.2, 3.4, 3.5, section 1 items 2 and 5, step 11 and both section 9 rows name the
  owner. The PyTorch install in section 9 now waits on the owner allowing the dependency (C4).
- **Medium, DEC-265's form.** Every option of every choice now carries *Changes*, *Costs*, *Risks* and
  *Unmeasured*, checked by script over section 7; C8 and C9 gained a *Why*; C4's options were rewritten as four
  clauses each (T2 gains the loader's CPU contention with a match, from 3.5); C8's recommendation gained its reason.
  Costs with no source are stated as unpriced with what would price them (C5 (a)'s disk, C7 (a)'s owner time,
  T4's toolkit size). C2's recommendation said building "costs no machine time" against its own option's 3 hours;
  corrected.
- **Medium, C6 mixed two things.** C6 is now the data policy alone, (a) self-play only as DEC-002 has it, unchanged,
  so DEC-372 (5)'s sentence is true as written. The node budget is C6n, open until S029 un-parks, (a) 5000 nodes
  with a 20000-node control and (b) 100000 nodes. Section 1 counts ten choices and names C6n, not C6, as the
  blocking one; 3.4 and step 7 point to C6n.
- **Low, S126's price.** Step 2 now carries DEC-371's 7.4 / 21 / 89 h (2.5 / 7 / 30 days at 3 h, 0.4 / 1.2 / 4.9
  at 18). Step 3 is in the machine's order by DEC-372 (3), no longer "optional"; a new total row and section 1
  item 3 give steps 2 to 9 together: about 36 to 165 machine-hours, 12 to 55 days at 3 h, 2 to 9 at 18
  (arithmetic).
- **Low, nodes a move.** Re-derived from S122's `generate.log`: 2096070835767 nodes over 20984268 searches
  (20984267 considered and 1 incomplete) is 99888 a searched position; over 18786043 root rows 111576 (the old
  111575 truncated). The per-thread speed, 2.43 M, holds; a 5000-node move is 2.1 ms, not 2.3; at 0.895 root
  rows a search, 12 to 19 M rows an hour holds for a per-move overhead of 0 to 1.2 ms, not 1.3, so no corpus
  price moves.
- **Low, the disk.** 11.2 GB against 13 GB free did fit. Now: free space is a dated reading, 13 GB that morning
  and 9.6 GB at 14:51 (`df -h`), at which one TSV view does not fit; at 13 GB it would have left under 2 GB, and
  S122's three views at 150 M rows would be about 33 GB. 3.1 and C5's *Why* carry the same reading.
- **Low, "seven-anchor".** Dropped from section 2's gloss on DEC-258 (1), which now names S152's anchor mean.
- **The reading.** One dated paragraph near the top: G +334.88 +/- 18.89 against 232, R 3043.1, h 29.8 over six
  anchors at 10+0.2, a reading and not the claim, and DEC-372's summary of section 7 as the coordinator's on the
  owner's delegation. Sentences that spoke of "tonight's" reading now name S267's (section 1, section 2, section
  5 item 1, C1 (c), C2, section 9). The mark is claimed nowhere.

Not changed: 3.4's sentence that S352 "will count" F06's games is as of `81db9a3`; S352 has since landed with an
upper bound (DEC-373), which this document does not cite.

**The accepts, re-checked after the fixes.** (1) holds: the diff against `81db9a3` is two files under `adocs/`,
nothing un-parked. (2) holds: 3.2 to 3.7; the measured rate is S122's `generate.log` (S331's law-correct
`datagen`, 150000 games), the later measurement of the same tool than S082's stamp, which predates S331; the
trainer is the agent's to build and the owner's to run everywhere in the text; the evaluation's share of the
clock is stated as unmeasured on HEAD, with the readings that bound it and the profile that would measure it.
(3) holds: section 4. (4) holds: sections 2, 5 and 6, now with S126 at DEC-371's price. (5) holds: ten choices,
every option with its four clauses and every choice with its why and reasoned recommendation. (6) holds: no
other engine's code, table, data, weight or constant; every source with its licence in section 10; nothing new
from outside the repository was added. `tools/plan_prose_check.py` `--citations`, `--touches` and `--prose` flag
nothing over both files.
