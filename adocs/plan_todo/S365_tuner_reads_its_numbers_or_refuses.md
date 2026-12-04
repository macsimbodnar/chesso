id:         S365
goal:       the tuner refuses a number it cannot read whole, where today a mistyped option fits silently at another value
accepts:    (1) `tests/test_audit_tuner_options.sh` is registered and green, its red rows seen at `e6037c2` first: `--lambda O.5`, `--epochs x200`, `--validation O.2` and every other numeric option are parsed with an end-pointer check and refused by name with exit 1 on anything but a whole number in range; `--report`, `--patience` and `--epochs` below 1 are refused (`--report 0` dies on SIGFPE today), `--validation` outside [0, 1) is refused; (2) every option the usage text lists is covered by a row, and the usage line is corrected where it disagrees with the code; (3) every recorded fit command under `adocs/data/*.sh` still parses, shown by a script that feeds each one to the tuner with `--epochs 0` or a dry flag, so no recorded fit is retroactively refused; (4) `DEV_MANUAL.md` follows; both gated builds green; no `src/` change
touches:    tools/tuner.cpp, tests/test_audit_tuner_options.sh, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   any change to what an option does; `feature_audit`, `datagen` and `margin_census`, whose own option parsing is read and reported in the step file, each fixed here only if it is the same one-line change
decisions:  DEC-171
closes:     2026-12-01_tools_methods-F09
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_tools_methods-F09`, low. A fit launched with a mistyped lambda runs for tens of minutes as a different
experiment and exits 0. S126's fit was launched by a script with literal numbers and is not affected. Lands after
S126 closes, so the tuner a fit froze is not edited under it.

## Amended 2026-12-04, DEC-394: what its `excludes:` reports goes to S395

`feature_audit`, `datagen` and `margin_census` keep their place in `excludes:`: their option parsing is S395's, filed
for it, and S395 reuses this step's end-pointer check. This step's report on them, the `excludes:` clause's "read and
reported in the step file", is S395's input; a fix that is the same one-line change may still land here, and S395
then records it as done.
