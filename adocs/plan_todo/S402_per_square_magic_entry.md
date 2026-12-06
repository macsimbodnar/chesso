id:         S402
goal:       each slider lookup reads one per-square entry holding its mask, its magic and its shift already subtracted, so the `64 - relevant_bits[index]` arithmetic GCC rebuilds at every inlined lookup is gone on every platform; that every attack set and every node stays the same is a requirement the step proves (perft and INV-6), not a property it may claim from the construction
accepts:    (1) **perft and INV-6 first**: perft node counts unchanged, and `tools/search_bench.py` node counts and best moves identical to the parent, the `chesso bench` total equal, in both builds; until this holds the step has shown nothing about node identity; (2) **the attack tables' contents unchanged**, held by a test over every square that compares the lookup with `precompute_bishop_attacks` and `precompute_rook_attacks` (src/bitboard.cpp, the ray walk the tables are built from) on a fixed occupancy sample, or by the existing slider tests if they already do that (the step says which); it is seen red under a mutant that stores a wrong shift for one square; (3) written from the magic-bitboard literature's description of the layout, in DEC-221's form; (4) **the speed verdict by DEC-266's timing protocol**, as S401's accept (4) states it, a zero recorded as zero; the same clause on an SPRT; (5) DEC-141's second tier: the generator is touched
touches:    src/bitboard.hpp (`get_bishop_attacks`, `get_rook_attacks`), src/bb_tables.hpp, src/bitboard.cpp (the tables' initialisation), tests/
excludes:   PEXT (S032); fancy or black magics and the tables' size (DEC-021); any change to the attack tables beyond where the lookup reads its mask, magic and shift
decisions:  DEC-021, DEC-141, DEC-221, DEC-266, DEC-392
closes:
blocks:
paused_by:
author:
done:

## Why

Proposed by S345's second profile audit (`adocs/data/S345_profile_audit.md`, "Next, the slider lookups"), ranked
third of four there, behind S401 and S032. Filed by the coordinator's allocation on 2026-12-06 after S345's fast
check. It is the portable half of S032's target: on the Mac, which has no PEXT, it is the only one of the two that
applies. If it lands before S032 it becomes S032's fallback path, and S032's own gain is less by this step's part.

**Carried to phase three.** S345's 2026-12-04 amendment lands no speed change in phase one; DEC-392 (1) makes S126
the release's only strength work, and a speed change alters timed play.

## What it rests on, measured

Callgrind on `02c12ad` (`adocs/data/S345_profile_detail.txt`; raw files in `S345_profile_run.tar.xz`, the owner's
archive from S358's pass):

- The slider lookups are 7.41 % of `chesso bench`'s instructions and 7.10 % of pos11's.
- The shift lines, `64 - relevant_bits[index]` in `get_bishop_attacks` and `get_rook_attacks`, are 2.61 % and
  2.55 %.
- Statically, 6.6 instructions a bishop site and 4.3 a rook site, over 85 and 86 inlined sites (`objdump` of
  build-prof's binary through `adocs/data/S345_profile.py disasm`). The static count weighs every site alike. Read in
  round one on the profiled binary; round two's re-read on a rebuilt one, whose `.text` differs for a cause not
  investigated, gave the same counts.

## What it might buy, an estimate

**+0.8 to +1.5 % nodes a second** on bench, +0.8 to +1.4 % on pos11. Not a measurement. Printed by
`adocs/data/S345_profile.py detail` ("Estimates"). At both ends it removes the shift lines' excess over two
instructions a site (a load of the stored shift and the shift), 1.64 % of bench's instructions:

- **Low end.** At 0.25 cycles each.
- **High end.** At 0.455 cycles each (pos11 0.460), the largest price consistent with the measured cycles once every
  misprediction in the run carries the model's least price, 0.5 x 15 cycles.

Lower still if the removed work sat in issue slots that were idle anyway: the shift amount is off the occupancy's
dependency chain, and this method cannot exclude that. The band is under DEC-266's 2 % threshold, so its stricter
method reads it. The whole band is above every A/A floor measured in the six sessions here (0.14 to 0.78 %), so a
zero is not the expected reading; its low end sits just above the highest floor, and the change counts only when its
own interval lies wholly beyond the session's floor.

## Order and price

Phase three, after S401 and beside S032. Agent work, then one timing session under DEC-266 (about an hour of machine).
