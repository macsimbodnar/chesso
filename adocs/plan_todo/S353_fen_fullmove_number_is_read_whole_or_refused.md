id:         S353
goal:       a FEN whose fullmove number does not fit the board's field is refused or carried whole, never truncated without a word
accepts:    (1) the audit's reproduction, a fullmove number of 70000 loading as 4464, is a test case red first; (2) the loader either widens the field or refuses the FEN with the reason, whichever leaves `board_t`'s layout and the search's node counts untouched, the choice stated with what it costs; (3) the halfmove clock and every other numeric field of the loader are read for the same truncation and fixed or shown safe, each by a case; (4) `chesso bench` unchanged; both gated builds green; `MANUAL.md`'s FEN paragraph says what is refused
touches:    src/bitboard.cpp, tests/, MANUAL.md
excludes:   any change to what a legal FEN loads as
decisions:  DEC-171
closes:     2026-12-01_adversarial-F07
blocks:
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-01_adversarial.md`, F07, observed. No game reaches move 65536, so this is filler under DEC-171; a loader that silently
changes what it was given is the class `2026-09-10`'s FEN findings closed elsewhere.
