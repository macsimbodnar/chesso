id:         S345
goal:       the three low-priced steps at the end of the order are kept, retired or replaced on a reading: whether an independent description of the tablebase format exists, and where the evaluation's time goes since four families made it heavier
accepts:    (1) S129's first act, documents only: whether a description of the three-to-five-man compressed format exists that is independent of any engine's or prober's source and whose licence consents (DEC-104, DEC-016), with each source named and read, and the answer "retire", "keep" or "keep as a different step" put to the coordinator with its reasons; (2) a profile of `chesso bench` and of a fixed-depth search on the tree in force, in the form the 2026-10-08 performance audit used, read against that audit's figures and against S121's, S123's, S125's and S101's cost stamps: the five largest costs by function, and for each what it would take to cut it and what the cut is worth in nodes per second, each a measured share or marked an estimate; (3) a ranked list where S032 and S030 compete with the profile's findings on expected gain over risk, each against DEC-266's floor on this machine; (4) nothing is changed in `src/`: findings become steps, proposed with accepts lines
touches:    adocs/data/, adocs/plan_todo/S129_syzygy_three_four_five.md, adocs/plan_todo/S032_pext_sliding_attacks.md, adocs/plan_todo/S030_move_encoding_16_bit.md, adocs/plan_todo/S401_node_identical_move_picker.md (new), adocs/plan_todo/S402_per_square_magic_entry.md (new), adocs/plan_todo/S388_final_second_tier_and_mutation_pass.md (an amendment), adocs/plan.md
excludes:   writing a prober; any optimisation; any timing while a match plays (the profile is taken in a compile window and its figures are instructions and shares, not wall time)
decisions:  DEC-104, DEC-016, DEC-266, DEC-171, DEC-365
closes:     2026-12-01_plan_adversarial-F12
blocks:
paused_by:
author:     Opus 5.5 subagent, coordinated
done:       2026-12-06, round three after the second fast check -- (1) no description of the three-to-five-man Syzygy format exists that is independent of a generator's or prober's source: sixteen sources read and thirteen declined with their reasons, every search listed, no engine's or prober's source opened, one rule for a prober's API documentation (R13, D6), R11 failing T1 on its own text, D13 failing T1 by its author, and two more of the designer's threads that narrow two of seven gaps and close none; R15's one generator parameter named as in his code is recorded as "one identifier, not reproduced", its name and value nowhere in the tree, with T2's treatment of it and the shape scan's limit stated and the exposure logged (`adocs/data/S345_tablebase_sources.md`); proposed "keep as a different step", an own retrograde generator for three and four men, written into S129's file, its step text at the end of the sources file pending the owner's route; (2) a callgrind profile of `chesso bench` and pos11 on `02c12ad` (samply cannot record at `perf_event_paranoid` 2), `.text` byte-identical to the timed build, instruction totals within 0.07 % of `tools/perf_counters`' taken in the coordinator's window (`adocs/data/S345_profile_audit.md`, every figure printed by the reading, the detail or the reader's `disasm` mode, or named with its source; the raw files in the tarball for S358's archive pass): the five largest costs by source function, the evaluation stage 11.58 / 11.49 %, `negamax_at` 9.52 / 9.94 %, `pick_next_move` 9.47 / 9.11 %, `generate_moves_body` 4.44 / 4.25 %, `threat_terms` 4.13 / 4.46 % (prologues shown apart), each with its cut and its worth, every estimate derived from named assumptions or marked a guess, every upper corner held to the measured cycles by a printed cross-check, read against the 2026-10-08 audit like for like and against the four stamps one by one, S118 not subtracted; the per-call numbers given three ways, inclusive at the entry points named for a network's comparison while both stay out of line; (3) ranked against DEC-266's 2 % threshold and the six sessions' A/A floors (0.14 to 0.78 %): S401 the move picker (+4 to +10 %), S032 (+2.2 to +4.6 %), S402 a per-square magic entry (+0.8 to +1.5 %), S030 last (a guess, 0 to +0.5 %, proposed retired); S401 and S402 filed in `plan_todo/`, carried to phase three, INV-6 their first accept; dated amendments in S032's and S030's files; (4) nothing in `src/` changed (`git diff 02c12ad -- src/` empty); the release baseline re-taken on the tree S387 leaves, an amendment appended to S388's file, whose reading S391's record cites, S391's file left as `02c12ad` has it; no chess judgement made; TESTS run by the agent in round two in the S345 worktree 06:40 to 06:53 CET at nice 19, load 0.89 at the start: both builds 100 % of 81 fast tests passed, none skipped or not run, `./clang-format.sh --check` clean (CLANG_FORMAT_MAJOR=22); round three changed nothing under `src/`, `tests/` or `tools/` (text and the reader's constants only), so no build and no suite re-run is owed; the plan prose checks clean bare and in all five flagged modes and `tests/test_plan_citations.py` passing, re-run in round three; DEV_MANUAL.md and MANUAL.md checked, neither needs a change (neither describes a profiler; no UCI surface touched)

## Why

`2026-12-01_plan_adversarial-F12`: S129 calls its own ratio "the worst on the plan" and its first act, a
documents-only feasibility check, has waited since 2026-10-08; DEC-365 now names tablebases as the answer to the
lone-king conversions mop-up was built for, so whether they are reachable matters. S032 and S030 are priced at
about 1 % and 1 to 3 %, at or under what DEC-266 says this machine resolves, while the two profile-led findings of
2026-10-08 measured +7.16 % and +2.09 % and four families have since added 3 to 5 % each to the evaluation's cost.

## Shape

One Opus subagent. Part (1) needs no machine. Part (2) needs a quiet compile window of about half an hour and is
taken when the coordinator opens one.

## Amended 2026-12-04, DEC-392 (2) and DEC-394: what its answers now decide

Still phase one's, now (DEC-392 (2)). The goal's "kept, retired or replaced" is read for phase three: S129 is carried
there by the owner's ruling whatever (1) reads, and (1)'s answer is written into S129's file for then; S032 and S030
are carried there by DEC-394, and (3)'s ranked list is written into each of their files. No speed change lands in
phase one on this reading: a speed change alters timed play and is decided by SPRT (MEASUREMENT), and on an H0 of
S126 it alone would force the release gauntlet (S389), which DEC-392 (1) plays only on an H1. (2)'s profile is also the hand-crafted
evaluation's cost at the release, the figure a network's cost is later compared against. `touches:` keeps
`adocs/plan.md`, for the coordinator to carry (1)'s answer into the Open list's part IV entry for S129.

## Part (1), 2026-12-06: no independent description exists; proposed "keep as a different step"

The reading is `adocs/data/S345_tablebase_sources.md`, and the answer is written into S129's file as a dated
section. No description of the three-to-five-man format exists that passes the test it states: the author learned
the format by designing it or from the files (T1), in prose, not in the source's identifiers (T2), readable (T3).
The designer's own prose and the wiki pass and describe the design, not the file. The one first-hand text that
reaches the layout (the designer's posts of 2022-10-15 and 10-16) is written in his source's identifiers and was not
read. A Stack Exchange answer says it is based on the probing code and was not read. Proposed: an own retrograde
generator for three and four men inside the engine, in place of a Syzygy prober (`adocs/data/S345_table_sizes.py`
for the sizes). The decision is the owner's.

Round two, the same day, after the fast check: two more of the designer's threads read (2013 and 2018-2019; the
latter gives the compression's serialisation in outline, not enough to read a file), two candidates declined by
title and summary, one rule for a prober's API documentation applied to both cases it covers, and the ECAI 2024
paper reclassified as failing T1 on its own text. The answer and the proposed route are unchanged. The step route
(A) would file is written, goal and accepts, at the end of the sources file, and S129's section points to it.

## Part (2), prepared 2026-12-06: the instrument

samply, the 2026-10-08 audit's profiler, cannot record on the workstation while `kernel.perf_event_paranoid` is 2,
and lowering it needs root (TOOLCHAIN.md). The profile is taken instead with valgrind's callgrind (instruction counts
per source line, with simulated caches and branches), beside `tools/perf_counters`' real instructions and cycles:
`adocs/data/S345_profile.sh`, read by `adocs/data/S345_profile.py`.

## Part (2), 2026-12-06: the profile, the ranking, S126

Taken 05:20 to 05:51 CET on `02c12ad` (`adocs/data/S345_profile_audit.md`; the reader's whole output beside it). The
counters ran in the coordinator's window (load 0.17 to 0.78), the callgrind stage after it; its counts do not depend
on load. `build` and `build-prof` have byte-identical `.text`; bench 4586026 and pos11 36598416 nodes on both, and
under callgrind.

- **(2)** The five largest costs by source function, bench and pos11 instruction shares: the expensive evaluation
  stage's own lines 11.58 / 11.49 %, `negamax_at`'s own lines 9.52 / 9.94 %, the selection sort `pick_next_move`
  9.47 / 9.11 %, `generate_moves_body` 4.44 / 4.25 %, `threat_terms` 4.13 / 4.46 %; next, the slider lookups,
  7.41 / 7.10 % together. Only the selection sort has a cut meant to be behaviour-neutral (the same first-maximum
  pick without a data-dependent branch; estimate +4 to +10 %, derived with its assumptions named); the lookups have
  two (a per-square magic entry, +0.8 to +1.5 %; PEXT, +2.2 to +4.6 %); the other four none. Every upper corner is
  held to the measured cycles: no corner implies more cycles than the run measured (round three). That the cuts leave
  every node unchanged is a requirement each step proves by INV-6, not a finding of this audit. Read against the
  2026-10-08 audit, its scan count like for like in `negamax_at` (its S268 and S269 targets shrank; the selection
  sort did not), and the four cost stamps one by one (S101 and S121 stand, S123's per-call part stands, S125 went
  behind S118's table; about 9 and 11 % of the instructions now; S118's saving is not subtracted from the stamps,
  since it covered the whole pawn pass).
- **(3)** Ranked: S401 the move picker, S032, S402 the per-square magic entry, S030 last (a guess, 0 to +0.5 %) and
  proposed retired. Written into S032's and S030's files as dated amendments.
- **(4)** No `src/` change. The findings are filed as S401 and S402 in `adocs/plan_todo/`, carried to phase three by
  this step's 2026-12-04 amendment and DEC-392 (1), each with INV-6's proof as its first accept.
- **S126:** the ranking does not move with the refit (a note in the audit). The release baseline is re-taken on the
  tree S387 leaves, with the three per-call numbers recorded then: a dated amendment in S388's file, the step that
  holds the frozen tree in a compile window; the reading it leaves under `adocs/data/` is what S391's record cites.
