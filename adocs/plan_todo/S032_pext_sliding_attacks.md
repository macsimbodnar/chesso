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

## Amended 2026-12-06 by S345 (3): the profile's price, and its rank

Written by S345 (`adocs/data/S345_profile_audit.md`, its section "Next, the slider lookups"). No `accepts:` line is
rewritten.

- **What it targets, measured.** The slider lookups (`get_bishop_attacks`, `get_rook_attacks`, src/bitboard.hpp,
  inlined at 85 and 86 sites) are 7.41 % of `chesso bench`'s instructions and 7.10 % of pos11's on `02c12ad`
  (callgrind; its instruction counts match `tools/perf_counters`' within 0.07 %; `adocs/data/S345_profile_detail.txt`).
  By line on bench: the mask 1.52 %, the magic multiply 1.31 %, the shift 2.61 %, the table load 1.86 %, and the
  queen's call line 0.12 %. PEXT takes the first three into one instruction.
- **Its worth, an estimate:** −4.4 to −4.9 % instructions, **+2.2 to +4.6 % nps** on bench and +2.1 to +4.3 % on
  pos11. Not a measurement. The removed instructions are costed at 0.25 cycles each at the low end and, at the high
  end, at the largest price consistent with the measured cycles once every misprediction in the run carries the
  model's least price (0.455 on bench, 0.460 on pos11). The chain's shortening (and, multiply and shift, 5 cycles;
  PEXT 3) is not counted (`adocs/data/S345_profile.py detail`, "Estimates"; the audit names the assumptions). The
  low corner sits just above DEC-266's 2 % threshold, below which its stricter method applies, and the band falls
  below the threshold if the removed work sat in issue slots that were idle anyway, which the estimate cannot
  exclude. So the timing is planned by DEC-266's method (the 2026-12-01 amendment above), which reads a result on
  either side of 2 %. Every corner is above the A/A floors of the six sessions S345's audit cites (0.14 to 0.78 %).
  The "about 1 % of perft" below stands beside the published pair it quotes, 13.5 s against 12.8 s, which is 5.2 %
  of perft time; this profile prices the search directly instead.
- **Its portable half is a separate step, S402.** GCC rebuilds `64 - relevant_bits[index]` at every lookup, 6.6
  instructions a bishop site and 4.3 a rook site statically, 2.61 % of bench's instructions. One entry per square
  holding mask, magic and the shift already subtracted removes most of that on every platform, the Mac included:
  estimate +0.8 to +1.5 %. If S402 lands first it is this step's fallback, and this step's own gain is the figure
  above less S402's part, since both remove the shift lines.
- **Rank: second of four** in S345's list, behind S401, the move picker (estimate +4 to +10 %), ahead of S402 and
  S030. **Proposed: keep.** In phase two the evaluation's lookups go with the hand-written evaluation; the
  generator's, SEE's, the gives-check test's and the pins' stay.
