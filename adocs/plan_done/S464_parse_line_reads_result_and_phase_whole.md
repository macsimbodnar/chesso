id:         S464
goal:       `parse_line` in `tools/tuner_trace.hpp` reads a row's result and stored phase whole, a finite result in [0, 1] and a whole phase in range, or refuses the row
accepts:    (1) the defect first, observed and not assumed: a test hands `parse_line` a row whose result is `nan`, one whose result is `1.0x` and one whose phase is `18x`, and each is seen taken on this step's starting tree before the fix; (2) each is then refused with an `error` that names the column, and datagen's own rows, `1.0`, `0.5` and `0.0` with a whole phase, still parse to the same `line_t`; (3) S126's L2 corpus and its held-out file load with the same row counts as before; (4) the fast suite green in both builds
touches:    tools/tuner_trace.hpp (`parse_line`), a test that includes it; written 2026-12-17 by the implementing subagent: tests/test_eval_trace.cpp is that test, and DEV_MANUAL.md, whose S365 paragraph says every number the tuner reads is read whole and whose S395 paragraph follows it
excludes:   the score column, which `tuner_target::parse_score` already reads; the FEN's move number, which S399 reads whole; `tools/option_number.hpp`, which reports to stderr by option name and does not fit a per-row reason
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on scratch `1fb4e1ba` (S399 and S395 over `77cce61b`) in `chesso-s464`
done:       2026-12-17 -- on scratch `1fb4e1ba` (S399 + S395) in `chesso-s464`: T1 red first on the base's `tools/tuner_trace.hpp`, `nan`, `1.0x` and `18x` each taken, 24 assertions with 6 failed; then T1 to T3 40 of 40 and the seven tests that read through the header 7 of 7 in `build` and `build-tune`; S126's L2 corpus and its held-out file load 6064697 and 1283495 rows, 132716 games, start error 0.080553 / 0.079387 on the base's tuner and this tree's alike; M1 to M4 killed; format, text, index and provenance checks clean. The landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, so no bench and no `tools/search_bench.py`; no search, generator or `make_move` change and no pruning rule, so the Debug self-play and `tools/mutation_check.py` are not owed; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change; S468 filed

## Why

Found while doing S399, on 2026-12-17, by reading the code; S353's amendment to S399 named these two calls as the
same class as the move number's `atoi`. `parse_line` reads the result with `atof` and the stored phase with `atoi`,
then checks `result < 0.0 || result > 1.0`. `atof` reads the longest prefix that looks like a number, so `1.0x` is
1. It also reads `nan` as NaN, and every comparison with NaN is false, so a NaN result passes the range check and
becomes a label the gradient sums. `atoi` on the phase takes `18x` as 18; the stored phase is read for its range
only, so that one is harmless beyond the misread row.

Filler under DEC-171: no play, no UCI surface, no reported score. datagen writes the result as `%.1f` and the phase
as `%d`; on S126's L2 corpus every result is `1.0`, `0.5` or `0.0` (2650239, 1865808 and 1548650 rows) and every
phase is digits, counted by `awk` on 2026-12-17. No corpus in use is known to hold a bad row.

## Work

Part one, 2026-12-17 from 11:32, on the scratch commit `1fb4e1ba`. Text only, no build and no run, the machine held
by others; the two L2 files read by `awk` only.

**The change.** `parse_line()` in `tools/tuner_trace.hpp`, and nothing else in `tools/`:

- The result is read by `std::strtod` with an end pointer, the shape of `tuner_target::parse_score()`: refused when
  nothing is read or anything follows the number. The range test is `!(result >= 0.0 && result <= 1.0)`, so a NaN
  fails it; an infinity fails it too, with no separate `isfinite`. Reason: "unusable result column, not a number in
  [0, 1]".
- The stored phase is read by `tuner_split::whole_number()`, S399's digit loop, already reached through
  `tuner_split.hpp`, which `parse_line()` calls for the ply and the id: no sign, no space, no trailing character,
  nine digits at most. Refused above `GAME_PHASE_MAX`. Reason: "unusable phase column, not a whole number in [0,
  N]", N printed from `GAME_PHASE_MAX`.
- The order of the reads is unchanged: result, phase, score, ply, id. The old joint reason, "result or phase out of
  range", is gone.

**The phase's range** is 0 to `GAME_PHASE_MAX`, both ends in, the `#define` in `src/evaluation.hpp` beside
`game_phase()`. The code and the test write no maximum of their own: the test reads `GAME_PHASE_MAX` and
`GAME_PHASE_MAX + 1`. When S426 moves the maximum to 40, the corpora written at 24 still read, every phase at most
24.

**Choices.**

- **`strtod` and not a digit pattern.** The result keeps `parse_score()`'s leniency: a leading space, a sign, an
  exponent or a hex float that is whole and in [0, 1] is taken, as `" 7"` is a score. Datagen writes `%.1f`, so none
  occurs; a stricter form would be a second parser for a column that has one writer.
- **`tools/option_number.hpp` does not fit**, as the step's `excludes:` says: it prints to stderr by option name,
  and `parse_line()` runs on `load()`'s worker threads and hands its reason back in `error`.
- **`whole_number()` for the phase** is the read the row's id and ply already take, so the three integer columns of
  a row are read one way. A phase of `-0` or `+18`, which `atoi` took, is refused.

**The callers.** `parse_line()` has one: the worker lambda in `tuner_trace::load()`, which on a refused row records
`why + ": " + line` and the row's index; `load()` returns false with the earliest such reason, whatever the thread
count. No row is skipped: the whole load is refused. `load()` is called by `tools/tuner.cpp` (`main`, the corpus and
`--holdout`), `tools/feature_audit.cpp` and `tools/margin_census.cpp`, each printing `could not load <file>:
<reason>` to stderr and exiting 1, and by `tests/test_tuner_gradient.cpp`, whose fixtures write the result by
`operator<<` on `1.0`, `0.5` and `0.0` (`1`, `0.5`, `0`) and a phase within range, read the same now.
`tools/truncation_scan.cpp` reads its corpus by its own loop and never calls `parse_line()`.

**The tests**, three cases at the end of `tests/test_eval_trace.cpp`, which includes `tuner_trace.hpp` and is fast:

- T1, "parse_line refuses a result or phase it cannot read whole": accept (1)'s three rows, a result of `nan`, a
  result of `1.0x`, a phase of `18x`, each in a datagen row of seven fields; each refused, and its `error` holds
  "result column" or "phase column". 6 assertions.
- T2, "parse_line refuses a result or a phase out of range": results empty, `inf`, `1.5`, `-0.5`; phases empty,
  `-1`, `+18` and `GAME_PHASE_MAX + 1`; each refused, naming its column. 16 assertions. The base took the empty
  result, the empty phase and `+18`; not part of the red, which accept (1) fixes at three rows.
- T3, "parse_line reads datagen's rows as before": `1.0` at phase `GAME_PHASE_MAX`, `0.5` at 18, `0.0` at 0, each
  parsed to the FEN, the result as a float, score 17, ply 12, id 7. 18 assertions; a refused row checks only its
  parse, 1.

**The red needs no shim.** `parse_line()`'s signature and `line_t` are the base's, so this tree's test compiles
against the base's header as it stands. Stated before any run:

- T1 and T3 on the base's `tools/tuner_trace.hpp`: 2 cases, 1 passed, 1 failed; 24 assertions, 18 passed, 6 failed;
  each of the three rows logged, taken.
- T1 to T3 on this tree: 3 cases, 40 assertions, all passed, in `build` and `build-tune`.

Mutants of this tree's `tools/tuner_trace.hpp`, T1 to T3 together:

| mutant | edit | killed by | expected |
|---|---|---|---|
| M1 | the result's end check dropped | T1's `1.0x` | 3 cases, 1 failed; 40 assertions, 2 failed |
| M2 | the range test as `result < 0.0 \|\| result > 1.0` | T1's `nan` | 3 cases, 1 failed; 40 assertions, 2 failed |
| M3 | the phase read by `atoi()` again | T1's `18x`; T2's empty, `+18` | 3 cases, 2 failed; 40 assertions, 6 failed |
| M4 | the phase's top excluded, `>=` | T3's row at `GAME_PHASE_MAX` | 3 cases, 1 failed; 35 assertions, 1 failed |

**Accept (3), stated before any run.** The zero-epoch probe of S399: the shipped fit's `command.txt`
(`.tuning/s126/l2/fit/r2_m300/e20000`) with `--epochs 0` and `--out` and `--vector` moved to scratch, on the tune
build as S126 ran, at the base's header and at this tree's. Both: exit 0; `trace: 6064697 rows, 251382184 entries`,
`0 differ from evaluate()`, `the clamp binds on 8620`; `held out: ... 1283495 rows; 0 corpus rows stand on one of
its positions`; `6064697 positions, 132716 games, 6064697 train, 1283495 validation (17.4668%)`; `start: train
0.080553  validation 0.079387`, the error over every row's label, so a row whose result read otherwise would move
it. Each the reading of S399's run on its own tree. Peak memory near S399's 1925244 KB, the two within 32 MiB of
each other; wall time near 15.5 s, the two within a ratio of 0.67 to 1.5. By `awk` on 2026-12-17, every row of
both files has 7 fields and a phase of digits at most 24; the corpus's results are `1.0` 2650239, `0.5` 1865808,
`0.0` 1548650, and the held-out file's `1.0` 494717, `0.5` 478231, `0.0` 310547.

**Findings outside the step.**

- `tools/feature_audit.cpp` reads the stored phase again with `atoi` to count phase disagreements. It reads the same
  rows `load()` has just accepted, so the column is whole there now; inert.
- Six tools still read a numeric option by a prefix: `truncation_scan` (`--min` by `atof`, `--limit` and
  `--report` by `strtoull` without an end check), `eval_spread` (`--limit`, the same), `magic_gen` (`--seed`, the
  same), `make_book` (`--max-ply` by `std::stoi` and `--min-games` by `std::stoul`, which read a prefix and throw on
  none), `mate_trace` (`--stride` by `strtoul`, `--hash` by `atoi`) and `node_share_census` (`--depth` and `--hash`
  by `atoi`), counted by `grep` over `tools/` on 2026-12-17.
  None is among S365's or S395's tools. Filed as S468.

**Part two, 2026-12-17; logs in the coordinator's `.tuning/coord/S464/`.** One round, `S464_part1_r1.diff`: it held
`NO_COMPILE` from 12:06:33 to 12:11:19 and ended `S464-P2 RUN-DONE`; every reading below was stated before it ran.

- R1: T1 and T3 on the base's header, `2 | 1 passed | 1 failed` cases, `24 | 18 passed | 6 failed` assertions,
  logged `taken: result 'nan', phase '18'`, `taken: result '1.0x', phase '18'`, `taken: result '1.0', phase '18x'`.
- R2: `test_eval_trace`, `test_eval_model`, `test_audit_design`, `test_tuner_gradient`, `test_tuner_split`,
  `test_tuner_box`, `test_audit_tuner_options` 7 of 7 in `build` and `build-tune`; T1 to T3 40 of 40 in each; format
  clean.
- R3, accept (3), the zero-epoch probe on the tune build, base's tuner then this tree's: both `trace: 6064697 rows,
  251382184 entries`, `0 differ from evaluate()`, clamp 8620; `held out: ... 1283495 rows; 0 corpus rows stand on
  one of its positions`; `6064697 positions, 132716 games, 6064697 train, 1283495 validation (17.4668%)`; `start:
  train 0.080553  validation 0.079387`. Peak 1949360 KB to 1925200 KB, -24160 KB; wall 16.07 s to 15.83 s, ratio
  0.985. The awk counts as stated above.
- R4: M1 `40 | 38 | 2`, M2 `40 | 38 | 2`, M3 `40 | 34 | 6`, M4 `35 | 34 | 1`, each as predicted: all killed;
  restored, 40 of 40.
- R5 and R6: text checks, `S414-INDEX-OK` and provenance clean; the staged diff unchanged through the run.
