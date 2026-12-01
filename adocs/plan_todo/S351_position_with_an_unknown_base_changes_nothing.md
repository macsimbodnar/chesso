id:         S351
goal:       a `position` command whose base token is neither `startpos` nor `fen` leaves the board as it was and says so, and never applies its moves to the previous position
accepts:    (1) `tests/test_audit_position_unknown_base.cpp`, red at `d10092f`, is registered under the fast label and green: after `position startpos moves e2e4`, `position startpoz moves e7e5` leaves the position after 1. e4 and prints one `info string` naming the token; (2) the same for a `position` with no base at all and for `position fen` with a refused FEN followed by `moves`, each read and either shown already safe or fixed here; (3) `specs.md` and `MANUAL.md` describe the behaviour before `test_uci_surface`'s golden is refreshed, if it moves at all (SURFACE); (4) `chesso bench` unchanged; both gated builds green; the Debug binary self-plays four rounds with no `Assertion` (DEC-141)
touches:    src/chesso.cpp, tests/test_audit_position_unknown_base.cpp, tests/CMakeLists.txt, tests/test_uci_surface, adocs/specs.md, MANUAL.md
excludes:   any other command's parsing; tabs, which are S354's
decisions:  DEC-171, DEC-141
closes:     2026-12-01_adversarial-F05
blocks:
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-01_adversarial.md`, F05, observed: `position startpoz moves e7e5` after 1. e4 gives the position after 1. e4 e5. No GUI or
harness sends an unknown base, so this is filler under DEC-171, but a mistyped command should not move the board.
