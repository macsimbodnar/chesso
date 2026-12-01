id:         S029
goal:       a perspective network evaluation trained on chesso's own self-play
accepts:    the accumulator is updated incrementally through the S008 primitives and asserted against a full refresh in the debug build; the training program and the self-play data pipeline delivered and the run stated for the owner; then an SPRT of the returned network against the tuned hand-crafted evaluation
touches:    src/, plus a separate training program outside the engine
excludes:   any training data derived from another engine's evaluation or search (DEC-016); **running the training** -- the agent delivers the program and the data, the owner runs it (DEC-015)
decisions:  DEC-016, DEC-015, DEC-041, DEC-054, DEC-179, DEC-342, DEC-366, DEC-372
closes:
blocks:
paused_by:
done:

## Parked, 2026-08-13, DEC-054

NNUE is deferred by the owner: strength comes from search and the hand-crafted
evaluation instead. Parked is not retired — this file, its id and its plan.md
entry are all kept, the entry sits last in the pending order marked parked, and
nothing below is withdrawn. Starting this step again is a decision, not a
resumption.

## Amended 2026-12-01, DEC-179, DEC-366 and DEC-372: still parked; the phase, the un-parking and the trainer are the owner's

Written by S344 (`2026-12-01_plan_adversarial-F11`). **Nothing here un-parks the step**, and no `accepts:` line is
rewritten.

**Still parked.** DEC-054 parked it. DEC-179 (the owner, 2026-09-11): the mark is 3000 without a network, and S029
"is un-parked by a decision taken when S152 reads the mark, not before". S267's reading -- R 3043.08, h 29.78, over
six anchors at 10+0.2, a reading and not the claim -- fell in DEC-366 (3)'s outcome (a), which put the phase
question to the owner with S343's costed proposal, `adocs/past_the_mark_proposal.md`, and left the un-parking the
owner's. DEC-372 (2): three choices are the owner's and **nothing is done on them until ruled**; this step stays
parked and no network step starts. The coordinator's recommendations recorded there rule nothing. The section above
says the entry sits last in the list; DEC-342 has since put the three parked comment steps after it.

**What DEC-372 settled, each by changing nothing.** The machine runs S126, then S152's claim, then the network only
if the owner has opened it (C3 (a), DEC-372 (3)); finished runs are archived (S358) and corpora stay small until a
first net's verdict, a second disk asked of the owner then (C5 (b) and (c), DEC-372 (4)); self-play data only (C6
(a), DEC-002, as this file's provenance section has it); the owner runs every network training, Net 0's included
(C7, DEC-015 as amended by DEC-041, as this file's split of work has it); the hand-crafted evaluation stays compiled
when a net ships (C8 (a)); parallel search stays where DEC-175 put it (C9 (a)). DEC-372 (5).

**Open and the owner's**, restated whole from the proposal's section 7 as it stands at `41d5c3b`, in DEC-265's
form; the section names, figures and references below are the proposal's.

1. **The phase transition (C1).** *Why:* DEC-014 says "the transition between phases is a decision to be recorded,
   not a drift"; phase one reaches the level the published literature describes and phase two is experiment. The
   network and Lazy SMP are both published literature, yet DEC-179 puts the network after the mark and DEC-175 puts
   parallel search in phase two, so the mark ends neither phase by its definition. No agent can settle which phase
   the next work belongs to.
   - *(a) Phase one continues past the mark, redefined to include the network* (recommended). The mark becomes the
     network's entry gate; phase one ends when the network loop plateaus; phase two stays closed. Changes: this step
     becomes the next phase-one work, and DEC-175's parallel search stays in phase two. Costs: one decision. Risks:
     phase one has no natural end, and the plateau needs a definition (say, two consecutive H0s at one
     architecture). Unmeasured: nothing new.
   - *(b) Phase two opens at the mark*, with the network, Lazy SMP and experiments all in it. Changes: DEC-014's
     literature-first order ends now. Costs: experiments compete with the network for the same nights. Risks:
     DEC-014's own reason, that an experiment measured on a hand-crafted engine at 3000 may not transfer to the
     networked one that replaces it. Unmeasured: nothing new.
   - *(c) No transition yet*: the mark is claimed by S152 first, at both controls, and the question asked then, as
     DEC-179 reads. Changes: nothing until S152 reads. Costs: S152's 10 to 32 h before any network step starts.
     Risks: the agent lane idles on the network meanwhile. Unmeasured: the proposal's section 9 network figures --
     inference cost, the trainer's throughput, whether a net predicts better -- until S152 reads. (The proposal's
     cost also names S127's lane; DEC-372 (3) has since put that lane behind the first shipped net once the network
     opens, so it no longer comes first.)
   - Reason for (a): it keeps DEC-014's reason intact, to invent on the strongest platform, and the strongest
     platform the literature describes has a network; calling the network phase two would open experiment before
     that platform exists.
2. **When this step un-parks, and what it may do at first (C2).** *Why:* DEC-179 un-parks it "by a decision taken
   when S152 reads the mark", while DEC-366 (a) asks the phase question at S267's gauntlet, a reading that is
   expressly not the claim (DEC-369 (6)).
   - *(a) At S267's reading, the agent lane only* (recommended). Changes: the building steps of the proposal's
     section 6 step 4 start beside S126; no datagen and no network verdict until S126 has landed. Costs: agent time;
     about 3 machine-hours of gates and timings (2 to 4). Risks: the claim is still unread when network work starts;
     it can be read later on a pinned hand-crafted commit, since the hand-crafted evaluation stays compiled.
     Unmeasured: the claim's second control, until S152.
   - *(b) At S152's claim*, as DEC-179 is written. Changes: nothing in the written plan; the agent lane waits for
     S152. Costs: the network's lead time, the longest on the plan, starts one or two runs later. Risks: none new.
     Unmeasured: the section 9 network figures until S152 reads, 10.4 to 31.9 machine-hours after S126.
   - *(c) Now, whatever the reading.* Changes: the building steps start without waiting for the reading; since it
     fell in outcome (a), (c) starts when (a) does. Costs: as (a). Risks: none left since the reading. Unmeasured:
     as (a).
   - Reason for (a): building costs about 3 machine-hours of gates and no datagen, the lead time is the longest on
     the plan, and nothing measured is lost.
3. **The trainer and its dependencies (C4, DEPS).** *Why:* the owner deferred it on 2026-09-28; every network run,
   Net 0's included, depends on it, and a dependency is the owner's to allow. The proposal's section 3.5 has what
   each option buys and costs.
   - *T1, own C++ on the CPU.* Changes: a network trainer in C++20 beside `tools/tuner`; no new dependency. Costs:
     agent time; every one of the owner's runs holds the 12 CPU threads, guessed at 6 min to 1.3 h for Net 0, 0.8 to
     10 h for Net A and 6 to 70 h for Net B. Risks: the owner's runs and the matches contend for the machine that
     measures, the binding constraint; the slowest option. Unmeasured: its throughput, until Net 0's run.
   - *T2, own Python on PyTorch and CUDA* (recommended). Changes: PyTorch and numpy (BSD-3-Clause) and NVIDIA's CUDA
     runtime (NVIDIA's licence, not open source) enter `~/.venv/chess`; a few hundred lines of own Python. Costs: a
     dependency; a few GB of disk (a guess) on a disk at 9.6 GB free; agent time; guessed at minutes to two hours a
     Net A run. Risks: Blackwell needs PyTorch 2.7 or later built with CUDA 12.8 (forum threads, unverified); the
     loader, not the GPU, is the limit, and its CPU threads share the cores a match plays on, so a run goes between
     matches or a match lowers `CONCURRENCY`. Unmeasured: whether the wheel runs on this GPU and driver, which an
     install, once allowed, answers in minutes; its throughput, until Net 0's run.
   - *T3, `bullet` (MIT).* Changes: `bullet` and its crates built with the Rust toolchain; the engine reads
     `bullet`'s export format. Costs: the least agent work; a Rust build of downloaded crates. Risks: another
     project's training code in the network's lineage, which DEC-104 permits as a tool while DEC-221's preference
     for implementing from a description points the other way; S264 refused Rust builds for the untrusted crates
     they download. Unmeasured: whether it builds and runs on this GPU; its throughput, until Net 0's run.
   - *T4, own CUDA C++.* Changes: the CUDA toolkit (NVIDIA's licence) installed; own GPU code, no Python. Costs: the
     most agent work; the toolkit's disk, unpriced. Risks: the most own code on a GPU path nothing here tests yet;
     the toolkit's Blackwell support, unverified. Unmeasured: its throughput, until Net 0's run; the toolkit's size.
   - Reason for T2: the machine's CPU is the scarcest thing on the plan and the GPU is idle; an own trainer keeps
     quantisation and export matched to the engine's own inference and keeps the originality claim whole; PyTorch
     is a framework, not chess code.

**Asked only when this step un-parks:** C6n, the node budget of a network corpus (5000 nodes with a 20000-node
control set, recommended, or the hand-crafted corpora's 100000), split from C6 by S343's fast check; no network
corpus is generated before then.

The Shape's "Training is a separate program in Python or Rust" stands until C4 is ruled.

## Shape

- Architecture: the standard `(768 -> N) x 2 -> 1` perspective network, `N` of
  256 to 512.
- The accumulator is updated incrementally in `make_move`, popped per ply in the
  search stack rather than reverse-updated -- which is exactly what S008 and
  S014 already put in place.
- Inference is integer SIMD. On this machine (DEC-049) that is AVX2, with VNNI
  where it exists; the requirement is integer SIMD throughput, not x86 as such
  -- published NNUE engines run the same inference on Apple Silicon via NEON.
- Training is a separate program in Python or Rust, not part of the engine.

## Provenance constraint

Training data comes from chesso's own self-play. **No data derived from another
engine's evaluation or search, ever** -- the provenance of the network stays
clean, and reproducing someone else's network is the opposite of what this
branch is for. Running another engine's binary as a tool creates no derivative
work and is fine. DEC-016, DEC-013.

## Split of work

The agent builds the training program, the self-play data generation and the
inference code, and states exactly what the run should be. **The owner executes
the training.** The network comes back and is measured by SPRT like any other
change. DEC-015.
