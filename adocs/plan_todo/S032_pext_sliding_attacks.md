id:         S032
goal:       use _pext_u64 for sliding attacks where BMI2 exists, keeping magics as fallback
accepts:    perft node counts unchanged on both paths; identical tools/search_bench.py node counts and best moves with PEXT on and off (INV-6); measured here, with the magics fallback still built and perft-verified
touches:    src/bb_tables.hpp, src/bitboard.cpp sliding attack generation
excludes:   fancy or black magics -- see DEC-021
decisions:  DEC-021, DEC-266
closes:
blocks:
paused_by:
done:

## Amended 2026-12-01, DEC-266 and S345: how its speed is read, and what it competes with

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten.

- **"Measured here" means DEC-266's method.** The owner ruled on 2026-10-11 that a behaviour-neutral speed verdict
  under 2 % on the workstation is read by S270's method: both sides built padded; an A/A of byte copies in the same
  session; interleaved pairs on `bench 16` and S020's 300 positions with `tools/perf_counters` and hyperfine wall;
  a change counts only when its cycles intervals on both workloads and its wall interval clear that A/A's floor the
  same way, and it is credited if instructions move the same way, otherwise only if two layout perturbations of both
  sides agree; anything else is recorded as zero. The section below prices this at about 1 % of perft, under 2 %,
  so the method applies, and DEC-266's consequences put gains under about 0.5 % beyond what this machine resolves.
  The perft and INV-6 clauses are unchanged.
- **It competes with S345's findings** (`plan.md`'s Open entry; `2026-12-01_plan_adversarial-F12`). S345 ranks this
  step against a second profile audit's findings on expected gain over risk, each against DEC-266's floor, and the
  three low-priced steps at the end of the order are kept, retired or replaced on that reading. This step sits
  behind S345 in the Open list, and an entry's dependencies are the entries above it.

## Measurable here since DEC-049

The machine this tree builds on has BMI2 (`grep -o bmi2 /proc/cpuinfo`), so the
step stopped being blocked when the work moved to it (DEC-049; the old text
predates the move and priced this as zero on ARM). Published comparisons put
PEXT at 12.8 s against 13.5 s for magics on Kiwipete perft(6), so call it about
1 % of perft. The dead-code hazard has inverted with the machine: the magics
path is now the one nothing exercises locally, and it stays built and
perft-verified because BMI2 is not universal and pre-Zen 3 AMD runs PEXT in
microcode, slower than magics.
