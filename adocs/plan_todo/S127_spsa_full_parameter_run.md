id:         S127
goal:       an SPSA run over the whole search parameter set as it stands after the search block, and an independent SPRT of what it returns
accepts:    the run is over the full set in src/search_params.hpp, which by then includes every margin, threshold and blend weight the search block added; the objective is games and the verdict is an **independent** SPRT against the incumbent, not the SPSA's own score; the run is detached with a terminal marker and a watcher that exits on it (AGENTS.md section 12); the shipped values are what the run returned, and any that agree with a published seed are noted as confirmations (DEC-084)
touches:    tools/, src/search_params.hpp
excludes:   the driver itself, which is S084; the first run over the pre-block set, which is S085
decisions:  DEC-084, DEC-041, DEC-139, DEC-222, DEC-202, DEC-258, DEC-295, DEC-367, DEC-368, DEC-371, DEC-372
closes:
blocks:
paused_by:
done:

## Amended 2026-10-08, DEC-258

S261 is the search block's own lane (DEC-222 (8)); this step is the last lane
of the cadence, after the evaluation block and S126's refit. Its axes are the
whole reachable set as it then stands, including those S099, S110, S111,
S023, S025 and S265 add, which no earlier lane fits.

## Amended 2026-12-01, DEC-367, DEC-368 and DEC-372: its place behind S126 and S152, verified at both controls

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten; this section says what
replaces what.

**Its place.** Replaces the 2026-10-08 section's "after the evaluation block and S126's refit" as the whole of its
ordering. S126 runs first and this lane follows it (DEC-367; DEC-371 (10): S126's H1 lands its paste, "then S127").
DEC-372 (3): behind S152's claim while the network is parked; once the owner has opened the network (DEC-372 (2)),
behind the first shipped net instead, since a net changes what the lane tunes against; either way earlier whenever
the machine would otherwise idle. The evaluation tail -- S102's screen, S266 and S133 -- is reserve (DEC-372 (1)),
so the lane does not wait for it.

**The verification.** Replaces the 2026-09-19 section's "verified by an independent `{0, 5}` SPRT at 8+0.08
against the incumbent", read beside a 1000-pair estimate at 32+0.32: DEC-368 verifies this lane's vector **by SPRT
at the harness and by SPRT at 32+0.32**, two verdicts, each independent of the SPSA's own score as the accepts
require; the second's bounds, worst case and abort rule are the pre-registration's (DEC-143). The 2026-09-19
section's recorded risk, a real longer-control gain reading zero at 8+0.08, is what the second verdict answers.

**The axes the 2026-10-08 section names.** Of "those S099, S110, S111, S023, S025 and S265 add", only S099's
pawn-keyed correction is in the tree, relanded by S286. S110 and S111 read H0 and were not kept; S023's verdict 1
read H0 and was reverted (`0cdd39a`), so no capture-history axis exists; S025 and S265 are reserve files. The set
stays what `src/search_params.hpp` declares when the lane is sized, as the accepts say. Beyond the declared axes,
DEC-295 leaves this lane the correction table's size, whose census S286 did not re-take.

**What S126 moves under it.** If S126's refit lands, DEC-371 (9) moves `CorrHistMax`'s range with `PAWN` (DEC-307
(2)), and DEC-371 (6) may move the clamp's margin in `src/search_params.hpp`; the lane reads its ranges from the
tree it starts on.

## Two runs, not one

The old plan put SPSA last on the argument that it "tunes the constants every
step above it adds, so it cannot precede them". That is right about this run
and wrong about the first one, which is why S084 and S085 moved to the front.

The evidence that the *existing* set is mis-set, measured 2026-08-19 on the
tune build at depth 12: `MaxQsearchDepth` **was** 8 when this was written and
**the bound binds**. S085 shipped 19 on 2026-08-21, so the sweep below is the
argument that moved it and not a claim about what compiles today. Raised
to 16 the Ruy Lopez position after `e4 e5 Nf3 Nc6 Bb5 a6` drops from 1038972 to
940880 nodes -- 9.4 % fewer -- and its score moves from 20 to 33 with a
different line; kiwipete goes the other way, 5167100 to 6061763; the endgame
position is unchanged. 16 against 32 is identical, so the natural depth is
under 16. The parameter is load-bearing, position-dependent and has never been
fitted. It is one of twenty in that file in the same condition.

## Deferred here 2026-09-05: a `NodesTime` clock for the sweep

R12 of `adocs/testing_strategy.md` (DEC-139): a `NodesTime` option in the tune
build, Stockfish's `nodestime` shape -- the clock, the increment and the move
overhead converted to nodes, so the soft and hard limits and the S089/S132
scaling still run on a clock hardware cannot disturb. fishtest uses it for
SPSA "removing noise introduced by inconsistent hardware speed", only "if the
value you're tuning is not susceptible to change significantly the nps". The
owner deferred the decision to this step's design: when the run is sized,
state whether it plays wall time or node time, and if node time, that the
verdict SPRT is wall time regardless and that the bias -- a change that spends
time to save nodes looks better than it plays -- is accepted for the sweep
only. Half a day to build, behaviour-neutral in the shipping build, proved on
the bench signature.

## Amended 2026-09-12: `TmHardPercent` is out of the set, DEC-200

S214's `spsa_driver.py check` probes every axis for reachability and fails by
name when both bounds search identically. Over the full 28-axis set it reached
27 and named **`TmHardPercent`** as the one no node-count probe reaches: at the
shipped `TmSoftPercent` the scaled soft limit never exceeds the hard one, so
the hard timer fires only on an iteration overrunning its start by more than
11 %, and depths 9 and 13, three positions and five clock forms all tied.
"The full set in `src/search_params.hpp`" in the goal line therefore reads as
**27 axes**: this run's config excludes `TmHardPercent` with DEC-200 in its
comment, and `check` is the gate the config passes before the run starts. Its
value is decided by a direct SPRT, the way S089 decided the time manager, or by
a step that first makes it bind at the probe's control.

## Amended 2026-09-19: the last run of a cadence, DEC-222

SPSA is no longer one step. DEC-222 adds a cadence: one lane per completed
block, over the axes that block added, sized like S222's and S231's -- eight
to nine hours on this machine, a night under DEC-155 -- never the 28k-to-200k
game sessions the 2026-09-19 analysis found in the open-source record. Each lane's
vector is verified by an independent `{0, 5}` SPRT at 8+0.08 against the
incumbent (S085's shape), read beside DEC-202's block-boundary 1000-pair
estimate at 32+0.32, with the recorded risk that a real longer-control gain
can read zero or negative at 8+0.08: five of the record's seven
dual-control sessions did (review F07). This step is unchanged in content --
the full set, after the search block -- and becomes the last run of that
cadence rather than the only one.


## Carried out of phase one, 2026-12-04, DEC-392 (1) and DEC-394

Not played in phase one. The owner took S126 alone as the release's strength work, and this lane goes behind the
first shipped net, where DEC-372 (3) already placed it once the network opened and DEC-392 (1) keeps it: a lane
fitted now is fitted to the evaluation the network replaces. Which phase it then belongs to, two or three, is not
ruled, and no work hangs on it now. `tools/spsa_driver.py`'s two fixes, S364 and S378, still close in phase one
(DEC-171), so the driver is sound when the lane returns; DEC-139's `NodesTime` clock, DEC-200's `TmHardPercent`, the
methods study's proposal 7 and DEC-368's trigger ride with this step.
