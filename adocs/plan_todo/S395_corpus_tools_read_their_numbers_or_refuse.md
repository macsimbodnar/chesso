id:         S395
goal:       `datagen`, `feature_audit` and `margin_census` refuse a number they cannot read whole, as S365 makes the tuner do, where today a mistyped option runs at another value
accepts:    (1) a test first, its red rows seen on today's tree: for each of `tools/datagen.cpp`, `tools/feature_audit.cpp` and `tools/margin_census.cpp`, every numeric option given a value that is not a whole number in range (`x200`, `O.5`, a trailing letter, a negative count, an overflow) is refused by name with a non-zero exit, where today `atoi`, `atof` or `strtoull` without an end check reads a prefix or zero -- `--nodes 1e5` as 1 node, `--k O.7` as 0, after which `margin_census` falls back to the vector's K without a word, a fallback the step removes or reports; (2) S365's end-pointer check is used, not a second one: one parser in a shared header or the same function in each tool, the step says which; (3) every option each tool's usage text lists is covered by a row, and the usage is corrected where it disagrees with the code; (4) every recorded invocation of the three tools under `adocs/data/*.sh` still parses, shown by a script that feeds each one with a dry flag or a zero budget, so no recorded run is retroactively refused; (5) `datagen`'s games are unchanged at the same arguments: a short fixed-seed run before and after gives byte-identical output; (6) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/datagen.cpp, tools/feature_audit.cpp, tools/margin_census.cpp, tools/tuner.cpp (only to share S365's parser), tests/ (the new test), tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   what any option does; `datagen`'s rules, which are S357's; the tuner's own options, which are S365's
decisions:  DEC-171, DEC-394
closes:
paused_by:
author:
done:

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
