id:         S365
goal:       the tuner refuses a number it cannot read whole, where today a mistyped option fits silently at another value
accepts:    (1) `tests/test_audit_tuner_options.sh` is registered and green, its red rows seen at `e6037c2` first: `--lambda O.5`, `--epochs x200`, `--validation O.2` and every other numeric option are parsed with an end-pointer check and refused by name with exit 1 on anything but a whole number in range; `--report`, `--patience` and `--epochs` below 1 are refused (`--report 0` dies on SIGFPE today), `--validation` outside [0, 1) is refused; (2) every option the usage text lists is covered by a row, and the usage line is corrected where it disagrees with the code; (3) every recorded fit command under `adocs/data/*.sh` still parses, shown by a script that feeds each one to the tuner with `--epochs 0` or a dry flag, so no recorded fit is retroactively refused; (4) `DEV_MANUAL.md` follows; both gated builds green; no `src/` change
touches:    tools/tuner.cpp, tools/option_number.hpp, adocs/data/S365_recorded_values.py, tests/test_audit_tuner_options.sh, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   any change to what an option does; `feature_audit`, `datagen` and `margin_census`, whose own option parsing is read and reported in the step file, each fixed here only if it is the same one-line change
decisions:  DEC-171
closes:     2026-12-01_tools_methods-F09
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `e3d8f988`, moved to `b6db09e4`, then to S426's tree (`0da50a7f`), in `chesso-s365`
done:       2026-12-17 -- on `eb042c43` (S426), the tree of `0da50a7f` where part two ran: 42 rows red first at the base's tuner, whose code is `e6037c2`'s; `test_audit_tuner_options` and `test_tuner_box` green in `build` and `build-tune`; 22 recorded values fed, none refused, 21 a run's own; the header line, the landed mask and the two `DEV_MANUAL.md` examples reach the corpus; M1 to M4 killed; format clean. Two stops, the header line refused and then not compiling, both fixed. No `src/` change. The landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

## Why

`2026-12-01_tools_methods-F09`, low. A fit launched with a mistyped lambda runs for tens of minutes as a different
experiment and exits 0. S126's fit was launched by a script with literal numbers and is not affected. Lands after
S126 closes, so the tuner a fit froze is not edited under it.

## Amended 2026-12-04, DEC-394: what its `excludes:` reports goes to S395

`feature_audit`, `datagen` and `margin_census` keep their place in `excludes:`: their option parsing is S395's, filed
for it, and S395 reuses this step's end-pointer check. This step's report on them, the `excludes:` clause's "read and
reported in the step file", is S395's input; a fix that is the same one-line change may still land here, and S395
then records it as done.

## Amendment, 2026-12-17, by the coordinator: `--epochs 0` stays

Accept (1) named two values below 1 that are defects, `--report 0`, which dies on SIGFPE, and `--patience` below 1,
and swept in a third that the record uses. `--epochs 0` is the zero-epoch K probe: 32 lines in 13 scripts under
`adocs/data/`, 30 of them outside comments (the S101, S121, S123, S125, S135 and S136 screens, S122's screen, corpus
and K check, S124's screen and K check, `S126_refit.sh`, `S126_close_readings.sh`), counted by `grep -- "--epochs 0"`
over `adocs/data/*.sh`, and `DEV_MANUAL.md` names it as S126's `k` stage; the subagent's first report said 33. Accept
(3) itself proposed it. So accept (1)'s "`--report`, `--patience` and `--epochs` below 1 are refused" reads
"`--report` and `--patience` below 1 and `--epochs` below 0 are refused"; nothing else of the accepts moves. The
coordinator's ruling under the owner's delegation, his to reverse. `touches:` gains the parser's header and accept
(3)'s script.

Second, at the fast check: the tuner reads and ranges each numeric option alone, in its option loop and before any
file is opened, so a recorded command parses exactly when each of its numeric values does. Accept (3)'s "feeds each
one" reads "feeds each of its numeric values", each alone. The coordinator's ruling, as above.

## Work

Part one, 2026-12-17 from 07:27, on `e3d8f988`: text only, no build and no run, the machine held by others. The
subagent stopped at 07:30 on the conflict above and went on at the ruling. Round two from 07:55, after the fast check,
on `b6db09e4`, S411's commit: the round-one diff applied there with `git apply --3way --index`; no file under
`tools/`, nor `tests/CMakeLists.txt` or `tests/test_tuner_box.sh`, differs between the two, so the readings below
hold. Round four from 09:20 on S426's tree, staged as the scratch commit `0da50a7f`, the same way. There
`tools/tuner.cpp` differs from `e6037c2`'s in one comment only, and `tools/tuner_trace.hpp` by S426's
behaviour-neutral change; `tools/datagen.cpp` and `tools/feature_audit.cpp` moved, and the readings of them below were
checked again there and hold.

**The parser.** `tools/option_number.hpp`, header-only, two functions. `option_number::whole()` reads a whole number
in `[low, high]` with `strtoull` and refuses unless the first character is a digit or a plus, the end pointer is at
the end of the text, `errno` is not `ERANGE` and the value is in range. `option_number::real()` does the same with
`strtod`, refusing a first character that is a space, a non-finite value and a value outside `[low, high]`. It does
not ask `ERANGE`: an overflow reads as inf and is refused as not finite, and an underflow reads as 0 or a subnormal
and is taken as that, which no row could tell from a refusal with a wrong message (the fast check). A half-open
interval is passed as the nearest double inside it, and the message prints the interval as text. Either prints
`<option>: cannot read '<text>' as ...` and returns false; `main()` exits 1. One function each, used at every numeric
site of `tools/tuner.cpp`'s option loop through two short lambdas; `whole()` is a template only to store into `int`,
`unsigned` and `uint64_t` without a temporary at each site. A value missing at the end of the line now prints
`<option>: no value follows it` before the usage when the option is one of the eighteen that take a value
(`VALUE_OPTIONS`); an unknown word there gets the usage alone, as anywhere. The post-loop `--lr` and `--lambda` checks
are gone, their ranges now the parser's; `tuner_target::valid_lambda()` is no longer called by the tuner and keeps its
own test in `tests/test_tuner_target.cpp`.

**Every option is parsed and ranged before any file is opened.** Read in `main()` at `e3d8f988` with this change: the
option loop reads and ranges every number; after it come the `--data` and `--threads` check, `--margin`'s
`search_param_set`, the `--lr` default, `only_mask()`, `freeze_mask()`, and only then the first file, the `--tie`
list, then `hash_file()` on `--data`.

**The ranges**, and where each comes from:

| option | range | from |
|---|---|---|
| `--epochs` | 0 to INT_MAX - 1 | accept (1) as amended; at the top the loop's `++epoch` cannot overflow |
| `--report` | 1 to INT_MAX | accept (1); 0 is `epoch % opts.report` by zero |
| `--patience` | 1 to INT_MAX | accept (1); below 1 the loop's `++since_best >= opts.patience` acts as 1 |
| `--threads` | 1 to 1024 | 0 was refused already; 1024 is a cap S365 chose, no bound having been stated |
| `--seed` | 0 to 2^64 - 1 | the widest: the field is `uint64_t`, and `strtoull` read it before |
| `--margin` | 0 to INT_MAX | the widest into `int`; LazyEvalMargin's own [0, 2000] stays `search_param_set`'s |
| `--k` | [0, DBL_MAX] | the coordinator's ruling: below 0 refused, since a negative K meant "fit" in silence |
| `--lambda` | [0, 1] | S075's `valid_lambda()`, as before |
| `--lr` | (0, DBL_MAX] | the check it replaces, `!(opts.lr > 0.0)`, plus finiteness |
| `--validation` | [0, 1) | accept (1) |

A leading space is refused in both parsers and a leading minus in `whole()`: `strtoull` skips the one and wraps the
other, `-1` to 2^64 - 1. A plus, `.5` and `1e-3` are read as before.

**The test**, `tests/test_audit_tuner_options.sh`, registered in both builds with the build's name as its second
argument. The audit's cases 0 to 4 unchanged; then 37 refused rows, each the bad value first and a quick tail after
(`--epochs 2 --report 1 --patience 1 --validation 0`, so a run stops at its first report), each requiring exit 1, no
table and `<option>: cannot read '<text>'`: a trailing letter, a letter for a digit, an empty value, an overflow, a
negative count, a leading space, `nan`, `inf`, and each end of each range, for every numeric option. A bare `--epochs`
at the end of the line, and a bare `--hold-level`, no option, which must get the usage without "no value follows it".
Four accepted rows: the zero-epoch probe, each range's ends, a plus, `.5`, `1e-3`; `--threads 1024` is read at a
missing corpus, ending at `could not hash`, so no row starts 1024 threads. One row with `--freeze`, `--tie`,
`--hold-levels`, `--vector` and `--optimiser`, one with `--holdout` on eight of `tests/test_tuner_box.sh`'s other
rows, and `--margin` by build. Last, every option `--help` names must be in the test's covered list. `timeout 20`
bounds each run where it exists, under ctest's own 60 s, so a hang is named by its row; ctest's timeout bounds the
script on macOS.

Of the 37 refused rows, nine were refused by the base already and are red there only because the base does not name
the option and the text: `threads_zero`, `lambda_nan`, `lambda_inf`, `lambda_high`, `lr_zero`, `lr_nan`, `lr_empty`,
and in the default build `margin_letter` and `margin_overflow`, by "needs the tune build". The other 28 are read as
another value by the base.

**The usage**: the header's line, a bare `--only all`, is refused since S126 (F09's "Beside it"). It now reads
`--freeze endgame_scale --hold-levels`. The first correction, `--hold-levels` alone, was still refused, at the knight
endgame half (part two's first R3); the second ended a `//` line with a backslash, which `-Werror=comment` refuses
(its R2), so the line is now split as `mate_trace`'s header splits its own. Taken from the landed fit's command,
`run_fit()` in `adocs/data/S126_refit.sh`, which freezes `endgame_scale` and ten more groups and terms, and checked
against `main()`'s refusals by reading: `held_levels()` holds an endgame level only when every `endgame_scale` column
is frozen and at `ENDGAME_SCALE_ONE`, which the shipped factors are; every cell and square of each level is then free,
no tie is read, and `held_gauges()` and the per-piece rank check see the same free material, table and mobility blocks
as the landed mask, so `mobility_levels_held()` passes and the run reaches `hash_file()`. The other ten are the
refit's choice, DEC-371 (2) and DEC-376 (1): the 73 columns that do not ship and the linear five, not a refusal.
`usage()`'s first line, `tuner --data FILE [options]`, is a synopsis and stays. Each numeric option's line states its
range, and `--patience` its default 20. A small addition by the coordinator: the two `DEV_MANUAL.md` examples that ran
a free `--only all` with `--freeze tempo,piece_placement`, under `--freeze` and `--lambda`, are refused the same way
since S126, and now freeze `endgame_scale` too and pass `--hold-levels`; part two runs each at a missing corpus.

**Accept (3)**, `adocs/data/S365_recorded_values.py`, the fast check's pair form, read and adopted. It takes the tuner
commands of `adocs/data/*.sh` and the `command   tuner` lines a run printed into the other files there, resolves a
value from the file's own assignment, a `${NAME:-d}` default, a `for NAME in` list or a one-`echo` function such as
`fit_args`, and feeds each distinct (option, value) pair alone, `--data` in a directory that does not exist. A pair
passes when the run exits 1 with `could not hash` alone. Two changes from the sketch: a several-word variable that
names another (`$FIT` holds `$THREADS`) is written out too, and `$(fit_args)` with no argument is read. A value only a
run held is listed as not fed, with no stand-in. Against a stub tuner here: 22 pairs fed, 21 values not fed, 9 of them
K read from a probe's file, 10 margins and 2 epoch caps from a function's argument. Its reading,
`S365_recorded_values.txt`, is written and staged by part two. A command recorded after S365 runs through the new
parser, so the record is closed.

**`excludes:`, read for S395** at `e3d8f988`, and again at `0da50a7f`. None is S365's one-line change, so none is
fixed here.

- `tools/datagen.cpp` `main()`: `--games`, `--nodes`, `--seed` by `strtoull(value.c_str(), nullptr, 10)`;
  `--random-plies`, `--max-plies`, `--opening-limit`, `--resign-score`, `--resign-plies`, `--quiet-limit`, `--hash` by
  `atoi`; `--threads` by `atoi` cast to `unsigned`, so `-1` is 4294967295 threads. Only `--threads 0` is refused, by
  the usage. A missing value prints the usage without naming the option.
- `tools/feature_audit.cpp` `main()`: `--plant-k` by `atof`, `--sample` by `atoll` cast to `size_t`. A finding:
  `--sample 0`, or any text `atoll` reads as 0, divides by zero twice, each `data.size() / sample` under `(data.size()
  > sample)`, which holds for any non-empty corpus: first in `report_identities()`, the identities pass, which runs
  first, then in the collinearity pass. A negative `--sample` wraps to a huge `size_t`, and both passes read every
  row. Its loop takes a value only `&& has_value`, so a missing value falls to the usage.
- `tools/margin_census.cpp` `main()`: `--k` by `atof`, then `(opts.k > 0.0) ? opts.k : vector_k`, so `--k O.7`
  silently takes the vector's K; `--threads` by `atoi` cast to `unsigned`, 0 meaning every hardware thread; `--also`
  items and `--loss-margin` by `atoi` with a range check of 1 to 2000, which a trailing letter passes. Its
  `read_vector()` already reads with `strtoll` and an end check; the `game` column by `strtoll` without one.

Stated before any run. On the base's `tools/tuner.cpp` the test exits 1 with 42 FAIL lines: cases 1 to 4 (case 1 exit
0, case 2 exit 136), the 37 refused rows and the bare `--epochs`; the accepted rows and the usage check pass. With
this tree it prints `ok` in `build` and `build-tune`. M1, the end check dropped from both parsers: 8 rows fail; M2,
both ranges dropped: 12; M3, `--report`'s floor at 0: 2; M4, the line printed after any last word: 1, `unknown_last`,
which the base passes. `S365_recorded_values.py` on this tree's two tuners: 22 pairs fed, none refused, 21 not fed.
The run list names each row.

Owed by part two: the red; the test green in both builds, with `test_tuner_box`; the recorded values; the header's
usage line, the landed fit's mask and the two corrected examples, each at a missing corpus, ending at `could not
hash`; the format check; M1 to M4 killed. No file under `src/` changes, so no bench and no `tools/search_bench.py`.
Not the search, the generator or `make_move`, and no pruning rule, so DEC-141's second tier is not owed. The full
TESTS command is the coordinator's commit gate.

## Readings, part two

Three runs of `p2_drive.sh`, the last on S426's tree from 09:59 to 10:00:41, lock taken at 09:59:34, each stage as
predicted. R1, the base's `tools/tuner.cpp` under the new test: exit 1 and the 42 predicted rows, `42 failure(s)`;
`case 1` exit 0 with a table at lambda 0, `case 2` exit 136; 31 exited 0 with a table; the nine the base refused
already, and `missing`, exited 1 unnamed. R2: `test_audit_tuner_options` and `test_tuner_box` 2 of 2 in `build` and
`build-tune`, and the script `ok` alone on each. R3: 22 pairs fed, 0 refused, 21 not fed, the reading equal to the one
staged; the old header line refused by the levels check; the new one, the landed fit's mask and the two corrected
examples each ending at `could not hash`. R4: format clean. R5: M1 8 rows, M2 12, M3 2, M4 1, each exactly the
predicted set; the restored tree `ok`. R6: `S414-INDEX-OK` and every path covered.

Two stops, both found in this step's own change. The first run stopped at R3: the header line `--hold-levels` alone
was refused at the knight endgame half, since a held endgame level needs `endgame_scale` frozen; the line was taken
again from `run_fit()`, and the two `DEV_MANUAL.md` examples found refused the same way. The second stopped at R2: the
corrected line ended a `//` comment with a backslash, which `-Werror=comment` refuses; it is split as `mate_trace`'s
header is.

Left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds
and the format check on the tree it holds. With this change a build lists 122 ctest entries, 118 of them `fast`.
