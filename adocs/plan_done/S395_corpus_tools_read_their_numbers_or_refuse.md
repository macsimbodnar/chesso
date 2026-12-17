id:         S395
goal:       `datagen`, `feature_audit` and `margin_census` refuse a number they cannot read whole, as S365 makes the tuner do, where today a mistyped option runs at another value
accepts:    (1) a test first, its red rows seen on today's tree: for each of `tools/datagen.cpp`, `tools/feature_audit.cpp` and `tools/margin_census.cpp`, every numeric option given a value that is not a whole number in range (`x200`, `O.5`, a trailing letter, a negative count, an overflow) is refused by name with a non-zero exit, where today `atoi`, `atof` or `strtoull` without an end check reads a prefix or zero -- `--nodes 1e5` as 1 node, `--k O.7` as 0, after which `margin_census` falls back to the vector's K without a word, a fallback the step removes or reports; (2) S365's end-pointer check is used, not a second one: one parser in a shared header or the same function in each tool, the step says which; (3) every option each tool's usage text lists is covered by a row, and the usage is corrected where it disagrees with the code; (4) every recorded invocation of the three tools under `adocs/data/*.sh` still parses, shown by a script that feeds each one with a dry flag or a zero budget, so no recorded run is retroactively refused; (5) `datagen`'s games are unchanged at the same arguments: a short fixed-seed run before and after gives byte-identical output; (6) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/datagen.cpp, tools/feature_audit.cpp, tools/margin_census.cpp, tools/option_number.hpp, tests/test_corpus_tool_options.sh, tests/CMakeLists.txt, adocs/data/S395_recorded_values.py, adocs/data/S395_recorded_values.txt, adocs/data/README.md, DEV_MANUAL.md
excludes:   what any option does; `datagen`'s rules, which are S357's; the tuner's own options, which are S365's
decisions:  DEC-171, DEC-394
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on scratch `dd42236f` (S365's and S399's final diffs over `eb042c43`) in `chesso-s395`
done:       2026-12-17 -- on scratch `dd42236f` (S365 + S399) in `chesso-s395`, moved after unchanged onto `77cce61b` (S365) with S399's tree: 73 rows red first on the base's three tools, each named; `test_corpus_tool_options`, `test_datagen_exit`, `test_datagen_repetition` and `test_audit_tuner_options` 4 of 4 in `build` and `build-tune`, the script `ok` alone; 38 recorded values fed, none refused, 29 not fed; datagen's five outputs byte-identical to the base's at seed 395, 24 games, one thread; M1 to M4 killed, each exactly its predicted rows; format clean; text, index and provenance checks clean. One stop, the driver's own pipe, no reading lost. No `src/` change, no bench owed; no Debug self-play or `tools/mutation_check.py` owed, no `make_move`, generator or search change and no pruning rule; `DEV_MANUAL.md` follows, `MANUAL.md` checked, no change; S465 filed. The landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

## Why

The methods study's section 18 (`adocs/methods_study.md`): `tools/datagen.cpp` `main` reads every number with
`atoi` or `strtoull` and no end check, and the same class is in `tools/margin_census.cpp` (`--k` by `atof`) and
`tools/feature_audit.cpp` (`--plant-k` by `atof`). S365's `excludes:` left
them "read and reported in the step file, each fixed here only if it is the same one-line change", which gave what
is reported nowhere to go. `datagen` makes phase two's first corpus, so a silent misread there would label a
network's data. The coordinator's ruling of 2026-12-04 on the restructure's fast check (DEC-394).

## Order and price

After S365, whose parser it reuses, and before S357, which edits `datagen`'s rules. Machine: the gate and one short
`datagen` run in a compile window, minutes.

## Amendment, 2026-12-17, by the coordinator: accept (4) read as S365's was

Each of the three tools reads and ranges each numeric option alone, in its option loop and before any file is opened,
so a recorded command parses exactly when each of its numeric values does. Accept (4)'s "feeds each one with a dry
flag or a zero budget" reads "feeds each of its numeric values, each alone, to its tool"; a value only a run held is
listed as not fed. None of the three has a dry flag. The coordinator's ruling under the owner's delegation, his to
reverse. `touches:` gains the parser's header, accept (4)'s script and its reading, and the README rows; it loses
`tools/tuner.cpp`, which already reads through the shared header and needs no change.

## Work

Part one, 2026-12-17 from 10:24, on scratch `dd42236f` (S365's and S399's final diffs over `eb042c43`): text only, no
build and no run of the tools, the machine held by others.

**The parser** is S365's, `tools/option_number.hpp`: `whole()` and `real()`, unchanged, used at every numeric site of
the three option loops (accept (2): one parser in a shared header). The header gains one function, and this is why:
`tests/test_datagen_exit.sh` case 2 runs `datagen --opening-limit -1` to discard every opening, and `whole()` refuses a
minus by design. `option_number::integer()` is `whole()` over `strtoll` with a signed range: a sign, then a digit
first, the end pointer at the end, no `ERANGE`, the value in range, and the same message. It has one caller.

**What each loop does now.** Every numeric value goes through the parser and the tool exits 1 at the first one it
refuses, before any file is opened: `datagen` opens its outputs after the loop, `feature_audit` and `margin_census`
load the corpus after it. A value missing at the end of the line prints `<option>: no value follows it` before the
usage, for an option that takes one (`VALUE_OPTIONS` in each, as in the tuner); an unknown last word gets the usage
alone. `margin_census --also` reads every item between two commas, so `--also ''` and `--also 300,`, which `getline`
read as no item and as `300`, are refused. Its own range messages, "--also takes margins in 1 to 2000" and the
`--loss-margin` one, are the parser's message now.

**`margin_census --k`**: `atof` read `O.7` as 0, and `(opts.k > 0.0) ? opts.k : vector_k` then took the vector's K
without a word. `--k` is now refused at 0 or below or when not read whole, so the vector's K is taken only when `--k`
is absent, which is what the usage always said. The line stays: `opts.k` is 0 exactly when `--k` was not given.

**The ranges.** A range is the one the code already stated or, where none was, the widest the code takes without
hanging, wrapping, aborting or labelling a game wrong. The ones that are a choice are marked.

| tool | option | range | from |
|---|---|---|---|
| datagen | `--games` | 0 to (2^64 - 1 - 1000) / 100 | the widest: a worker's attempt cap is `share * 100 + 1000`; 0 plays none and exits 0, as before |
| datagen | `--nodes` | 1 to 2^64 - 1 | **a choice**: 0 is the search's `NODE_BUDGET_UNLIMITED`, so a move ran one uncapped iteration under a banner saying 0 nodes |
| datagen | `--random-plies` | 0 to INT_MAX | the widest; 0 is no random opening |
| datagen | `--max-plies` | 0 to INT_MAX | the widest; 0 plays no move, a draw with no row |
| datagen | `--opening-limit` | -1 to INT_MAX | **a choice**: -1 discards every opening (test_datagen_exit case 2), kept; any lower value meant the same, so one spelling is read |
| datagen | `--resign-score` | 0 to INT_MAX | the widest; a value below 0 meant what 0 means |
| datagen | `--resign-plies` | 1 to INT_MAX | 0 adjudicated every game at its first move, as lost by White when neither side was ahead |
| datagen | `--quiet-limit` | 0 to INT_MAX | the widest; 0 records nothing, as any value below it did |
| datagen | `--threads` | 1 to 1024 | 0 was refused already; 1024 is S365's cap for the tuner, a choice made there |
| datagen | `--seed` | 0 to 2^64 - 1 | the widest, the field's |
| datagen | `--hash` | `TT_MIN_MB` to `TT_MAX_MB`, 1 to 4096 | `tt_resize()` clamped anything else in silence, `-1` through `size_t` to 4096 |
| feature_audit | `--plant-k` | (0, +inf) | **a choice**: at 0 every planted label is 0.5 and no planted weight reaches one; below 0 the labels run against the score |
| feature_audit | `--sample` | 1 to 2^64 - 1 | 0 divided by zero, S365's finding |
| margin_census | `--k` | (0, +inf) | the fallback above |
| margin_census | `--threads` | 0 to 1024 | 0 is every hardware thread, the default, kept; 1024 as `datagen` |
| margin_census | `--also` items | 1 to 2000 | its own check, as before |
| margin_census | `--loss-margin` | 1 to 2000 | its own check, as before |

A leading space is refused; a plus, `.5` and `1e-3` are read where they were, as in S365. No recorded value is
refused by these ranges (accept (4)'s reading, below).

**The usage texts** (accept (3)). Each numeric option's line states its range, and each text ends "Every number is read
whole and in its range or refused (S395)". `feature_audit`'s text gains lines for `--plant-k`, with its default
0.7624, and `--sample`, with its default 200000 and what reads it: the identity pass's design and linearisation checks
and the collinearity pass. No line disagreed with the code otherwise. `feature_audit` has no `--help`: any word it
does not take prints the usage on stdout and exits 1, left as it is.

**The test**, `tests/test_corpus_tool_options.sh <datagen> <feature_audit> <margin_census>`, registered in
`tests/CMakeLists.txt` as `test_corpus_tool_options`, fast, in both builds. Every row runs one tool with `--out`, or
`--data`, in a directory that does not exist, so no row on any build plays a game, loads a corpus or starts a thread,
the base's included. 68 refused rows, each needing exit 1 and `<option>: cannot read '<text>'`: a trailing letter, a
letter for a digit, an empty value, an exponent, an overflow, a negative count, a space before the number, `nan`,
`inf`, and each end of each range, for every numeric option; two more for `--also`'s items, `300,30O,400` and `300,`.
Ten accepted rows, each needing the whole output to be the first refusal after the loop (`cannot write <out>`,
`could not load <data>: cannot read <data>`, or `cannot read <vector>`): each range's low and high ends, a plus, `.5`
and `1e-3`, and one per tool with the options that take no number. A bare value option at the end of the line per
tool, and an unknown last word per tool. Last, every option a usage text names must be in that tool's covered list,
and the count at least the options it lists (14, 12 and 7); `feature_audit`'s list carries `--only` and
`--hold-levels`, the tuner's, which its `--free` line names. `timeout 20` bounds each run.

**Accept (4)**, `adocs/data/S395_recorded_values.py`, S365's form; it imports `S365_recorded_values.py` for
`spliced()`, `values()` and the root, and does not edit it. It takes the lines of `adocs/data/*.sh` that run one of
the three, and the `command   <tool>` lines a run printed into the other files there. A line runs a tool when a word
ending in its name is followed by an option, or its head is a `"$variable"` whose assignment names the tool or
`census_for`, or by its options alone (`--leaf`, `--also` or `--loss-margin`, `--free`, `--plant` or a `--no-`
switch). Two additions to S365's reading of values: a bash array `"${NAME[@]}"` is written out from every literal
assignment of NAME, and a variable is also read from an indented assignment or one sharing a line, and through one
`${NAME:-$OTHER}`. Against stub tools here: 38 pairs fed, 31 of `datagen` and 7 of `margin_census`, 29 values not
fed, all a run's own: seeds and game counts computed per chunk or passed as a function's argument, K read from a
probe's file, margins chosen in a run, and `S122_generate.sh`'s settings read from another script at run time. No
recorded command passes a numeric option to `feature_audit`. The recorded values include `--resign-plies 100000`
(S352) and `--threads 2` (S331's smoke); `--opening-limit`, `--hash`, `--random-plies` and `--max-plies` appear in
none. Its reading, `S395_recorded_values.txt`, is written and staged by part two.

**Accept (5)**: two `datagen` runs, the base's binary and this tree's, at `--games 16 --nodes 2000 --threads 1 --seed
395 --leaf root,qs,pv --random-plies 8 --max-plies 400 --opening-limit 400 --resign-score 2000 --resign-plies 6
--quiet-limit 30000 --hash 16 --games-out games.tsv`, every numeric option given, each run in its own directory; the
four files and the stderr byte-identical. The output depends on the thread count: worker `i` plays its share of the
games from seed `seed + i`, and two workers' rows interleave in the order they finish. `--threads 1` fixes both.

**Stated before any run.** On the base's three tools the test exits 1 with 73 FAIL lines, the 68 refused rows,
`also_item`, `also_trailing_comma` and the three bare value options; the accepted rows, the unknown last words and
the usage checks pass. Against a stub of each tool's new parsing in Python it printed `ok`, and against a stub that
never names a value, the same 73. Mutants, each in `build`: M1, the end check dropped from `whole()`: 13 rows, those
whose text starts with digits in range (`games_trailing`, `nodes_exponent`, `random_plies_trailing`,
`resign_score_exponent`, `resign_plies_float`, `quiet_limit_letter`, `threads_float`, `seed_letter`, `hash_unit`,
`sample_exponent`, `also_exponent`, `also_item`, `loss_margin_trailing`); M2, `margin_census --k`'s floor at 0:
`k_zero`, the silent fallback back; M3, `--resign-plies`' floor at 0: `resign_plies_zero`; M4, `datagen` naming any
last word: `datagen_unknown_last`.

**Findings outside the step.** `margin_census` reads a row's game id with `strtoll` and no end check, S365's report;
filed as S465. Not an option, so not this step's.

Owed by part two: the red on the base's tools; the test green in `build` and `build-tune`, with `test_datagen_exit`,
`test_datagen_repetition` and `test_audit_tuner_options`, which runs the tuner through the changed header; the
recorded values; accept (5); the format check; M1 to M4 killed; the text checks; the final diff. No file under `src/`
changes, so no bench and no `tools/search_bench.py`. Not the search, the generator or `make_move`, and no pruning
rule, so DEC-141's second tier is not owed. The full TESTS command is the coordinator's commit gate.

## Readings, part two

Two runs of `.tuning/coord/S395/p2_drive.sh`. The first took the lock and passed R1, then stopped at R2 on its own
check, not on a reading: `ctest -N | grep -q` under `pipefail`, where `grep -q` can close the pipe while ctest still
writes. The list now goes to a file that is then grepped; no other pipe in the driver feeds `grep -q` or `head`. The
second ran from 11:15:53, when it took the lock, to 11:17:06, every stage as predicted.

R1, the base's three tools under the new test: exit 1, `73 failure(s)`, exactly the 73 predicted rows; each refused
row ran to the base's `cannot write`, `could not load`, `no K` or its own range message, and `threads_zero` to the
usage. R2: 4 of 4 in `build` and `build-tune`, the script `ok` alone in each, format clean; each build lists 119
`fast` entries. R3: 38 pairs fed, 31 of `datagen` and 7 of `margin_census`, 0 refused, 29 not fed, staged as
`S395_recorded_values.txt`. R4: both runs exit 0 in 1 s; `games.tsv` 24 lines, `pool.tsv.root` and `.qs` 2536,
`.pv` 2525, `stderr.log` 30, each `cmp`-identical. R5: M1 13 rows, M2 `k_zero`, M3 `resign_plies_zero`, M4
`datagen_unknown_last`, each exactly its set; the restored tree `ok`. R6: clean. R7: `S414-INDEX-OK`, provenance
covering every path.
