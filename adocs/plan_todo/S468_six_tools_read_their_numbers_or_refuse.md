id:         S468
goal:       `truncation_scan`, `eval_spread`, `magic_gen`, `make_book`, `mate_trace` and `node_share_census` refuse a numeric option they cannot read whole, as S365 and S395 make the tuner and three corpus tools do
accepts:    (1) the defect first, observed and not assumed: for each of the six tools, a test row per numeric option given a value that is not a whole number in range (`x200`, a trailing letter, a negative count, an overflow) is seen taken or crashing on this step's starting tree; (2) each is then refused by name with exit 1, by `tools/option_number.hpp`'s parser and not a second one; (3) every recorded invocation of the six under `adocs/data/` still parses; (4) the fast suite green in both builds
touches:    tools/truncation_scan.cpp, tools/eval_spread.cpp, tools/magic_gen.cpp, tools/make_book.cpp, tools/mate_trace.cpp, tools/node_share_census.cpp, tests/test_corpus_tool_options.sh or a sibling test, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   what any option does; the tuner's options, S365's; `datagen`, `feature_audit` and `margin_census`, S395's
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

Found while doing S464, on 2026-12-17, by `grep` over `tools/`. `truncation_scan` reads `--min` by `atof` and
`--limit` and `--report` by `strtoull` without an end check; `eval_spread` reads `--limit` the same way; `magic_gen`
reads `--seed` the same way; `make_book` reads `--max-ply` by `std::stoi` and `--min-games` by `std::stoul`, which
read a prefix and throw, uncaught, on none; `mate_trace` reads `--stride` by `strtoul` and `--hash` by `atoi`;
`node_share_census` reads `--depth` and `--hash` by `atoi`. A mistyped value runs at another one and exits 0, the
class of `2026-12-01_tools_methods-F09`. Filler under DEC-171: offline tools, no play, no UCI surface, no reported
score.

## Order and price

Any time; after S395, whose parser it takes. No machine beyond the gate.
