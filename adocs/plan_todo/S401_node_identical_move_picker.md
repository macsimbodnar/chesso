id:         S401
goal:       the move picker returns, at every pick, the move it returns today -- the first highest score in the unvisited tail -- by a scan with no data-dependent branch, so the selection sort costs less; that no node changes is a requirement the step proves (INV-6), not a property it may claim from the construction
accepts:    (1) **INV-6 first**: `tools/search_bench.py` node counts and best moves identical to the parent at two depths, and the `chesso bench` total equal, in both builds; until this holds the step has shown nothing about node identity, whatever the construction argues; (2) **a direct test** drives the new picker and today's loop over score lists with ties, at every length from 1 to `MAX_MOVES` and on both sides of any block width the scan uses, and requires the same pick sequence; it is seen red under a mutant that breaks a tie toward the later index (`tools/mutation_check.py`); (3) **portable**: any intrinsic has a portable path that the same test covers, and the tree builds on both machines; (4) **the speed verdict by DEC-266's timing protocol**, as S118's was: both sides padded, the session's A/A of byte copies, interleaved `bench 16` and pos11 with `tools/perf_counters` and hyperfine wall; credited only if cycles on both workloads and wall clear that floor the same way and instructions move the same way (or two layout perturbations agree), the plain 3 % rule above 3 %; a zero is recorded as zero. No SPRT is owed once (1) holds (CLAUDE.md's rule 2); if phase three's rules then read a speed change as altering timed play and require one (S345's 2026-12-04 amendment reads it so), the SPRT follows the timing, pre-registered in DEC-143's form; (5) **re-profiled**: `adocs/data/S345_profile.sh run` with a new `OUT` on the result, and the picker's share and mispredictions quoted before and after from `adocs/data/S345_profile.py detail`; (6) DEC-141's second tier, since it touches the search: four rounds of Debug self-play grepped for `Assertion`, and `tools/gate_extra.sh`
touches:    src/search.cpp (`pick_next_move`), tests/ (the direct test, registered in the fast label)
excludes:   sorting a stage once, or any change to the order among equal scores (play-altering: the 2026-10-08 audit's "checked, not findings", `adocs/audit/2026-10-08_performance.md`); `score_move`; the scores' type and the move list's layout (S030's)
decisions:  DEC-141, DEC-143, DEC-266, DEC-392
closes:
blocks:
paused_by:
author:
done:

## Why

Proposed by S345's second profile audit (`adocs/data/S345_profile_audit.md`, cost 3), ranked first of four there.
Filed by the coordinator's allocation on 2026-12-06 after S345's fast check.

**Carried to phase three.** S345's 2026-12-04 amendment lands no speed change in phase one; DEC-392 (1) makes S126
the release's only strength work, and a speed change alters timed play. This step waits for phase three like S032 and
S030, and its figures below are phase one's tree, to be read again on the tree in force then (accept (5)).

## What it rests on, measured

Callgrind on `02c12ad` (`adocs/data/S345_profile_detail.txt`; raw files in `S345_profile_run.tar.xz`, the owner's
archive from S358's pass):

- `pick_next_move`'s lines are 9.47 % of `chesso bench`'s instructions and 9.11 % of pos11's, 156 and 153
  instructions a pick, over 14.0 and 13.6 elements a pick.
- They hold 21.43 % and 21.66 % of all simulated mispredicted branches, the largest share of any function: the
  compare in the scan 10.3 M and 95.5 M, the loop's exit 7.7 M and 64.2 M.
- Almost all of it is the main search's copy: in `negamax_at` 9.15 % and 8.85 %, in `quiescence` 0.32 % and 0.26 %.

The real misprediction count is not known: `tools/perf_counters` counts instructions and cycles only, and
callgrind's predictor is a model of about 2004.

## What it might buy, an estimate

**+4 to +10 % nodes a second** on bench, +3.9 to +9.9 % on pos11. Not a measurement. Derived in the audit's cost 3
and printed by `adocs/data/S345_profile.py detail` ("Estimates"), from four assumptions, each named there:

1. a removed instruction costs at least 0.25 cycles (a four-wide core); its upper price is derived so that no corner
   implies more cycles than the run measured: 0.348 on bench and 0.349 on pos11 when mispredictions cost the high
   corner's 1.0 x 20 cycles;
2. a mispredicted branch costs 15 to 20 cycles;
3. real mispredictions are 0.5 to 1.0 times callgrind's;
4. a two-pass vector pick that keeps the first maximum costs 30 to 45 instructions a pick, counted from its
   instruction mix, not compiled.

The low end removes 3.85 % of bench's cycles, the high end 9.05 %. Every corner is above DEC-266's 2 % threshold,
below which its stricter method applies, and far above the A/A floors of its six sessions here (0.14 to 0.78 %), so
the timing should resolve it; if it does not, the zero is recorded.

## Order and price

Phase three, first of the speed items. Agent work, then one timing session under DEC-266 (about an hour of machine)
and one profile re-take (about 30 minutes, load-independent but for its 1.5 minutes of counters).
