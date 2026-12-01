id:         S354
goal:       the UCI reader splits a line on tabs as on spaces, as the protocol text allows
accepts:    (1) `tests/test_audit_tab_separator.cpp`, red at `d10092f` (`go<TAB>depth<TAB>1` gives no `bestmove`), is registered under the fast label and green; (2) every command the engine accepts is read once with tabs and once with runs of mixed whitespace and answers as with single spaces, by a table-driven case; a FEN's own fields keep their meaning; (3) `test_uci_surface` is refreshed only if its golden moves, after `specs.md` and `MANUAL.md` say so (SURFACE); (4) `chesso bench` unchanged; both gated builds green; the Debug binary self-plays four rounds with no `Assertion` (DEC-141)
touches:    src/chesso.cpp, tests/test_audit_tab_separator.cpp, tests/CMakeLists.txt, adocs/specs.md, MANUAL.md
excludes:   any command's meaning; S351's base token
decisions:  DEC-171, DEC-141
closes:     2026-12-01_adversarial-F08
blocks:
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-01_adversarial.md`, F08, observed: tokens separated by a tab are read as one token and the whole line is dropped. The
protocol text allows arbitrary white space between tokens. No GUI on record sends tabs, so this is filler under
DEC-171.
