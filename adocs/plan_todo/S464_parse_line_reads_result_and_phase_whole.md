id:         S464
goal:       `parse_line` in `tools/tuner_trace.hpp` reads a row's result and stored phase whole, a finite result in [0, 1] and a whole phase in range, or refuses the row
accepts:    (1) the defect first, observed and not assumed: a test hands `parse_line` a row whose result is `nan`, one whose result is `1.0x` and one whose phase is `18x`, and each is seen taken on this step's starting tree before the fix; (2) each is then refused with an `error` that names the column, and datagen's own rows, `1.0`, `0.5` and `0.0` with a whole phase, still parse to the same `line_t`; (3) S126's L2 corpus and its held-out file load with the same row counts as before; (4) the fast suite green in both builds
touches:    tools/tuner_trace.hpp (`parse_line`), a test that includes it
excludes:   the score column, which `tuner_target::parse_score` already reads; the FEN's move number, which S399 reads whole; `tools/option_number.hpp`, which reports to stderr by option name and does not fit a per-row reason
decisions:  DEC-171
closes:
paused_by:
author:
done:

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
