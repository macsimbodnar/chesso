id:         S460
goal:       a move played from a fullmove number of 65535 with Black to move never leaves the counter at 0, so the engine never prints a FEN it refuses to load
accepts:    (1) the defect first, observed and not assumed: a minimized test sends `position fen 4k3/8/8/8/8/8/8/4K3 b - - 0 65535 moves e8d8`, then `fen`, and is seen red on this step's starting tree, the `fen` reply ending `1 0` and that FEN refused by `position fen`; (2) the `moves` list is refused in S210's shape when a move would push the counter past 65535, with what that costs stated; the fix leaves `board_t`'s and `history_entry_t`'s layout and the search's node counts untouched; (3) every other writer of `fullmove_counter` read for the same wrap and fixed or shown safe, each by a case; (4) `chesso bench` unchanged; `tools/search_bench.py` identical at depths 9 and 12 against the parent (INV-6); both gated builds green; the Debug self-play of four rounds at 4+0.04 with no `Assertion` if `make_move` or `unmake_move` changes (DEC-141); `MANUAL.md` and `specs.md` say what a `moves` list past the counter's limit does
touches:    src/chesso.cpp, tests/, MANUAL.md
excludes:   the loader's fullmove refusal, which is S353's; the halfmove clock, which saturates since S210
decisions:  DEC-171, DEC-208
closes:
paused_by:
author:
done:

## Why

Found by S353 while reading what `make_move` does with the fullmove number (2026-12-17, at `59377168`). `make_move_impl`
raises `fullmove_counter`, a `uint16_t`, after Black's move with a plain `++`, and `unmake_move_impl` lowers it with
`--`. From 65535 with Black to move, a move takes it to 0 and the unmake back to 65535. The search undoes every move it
makes and nothing that searches reads the counter, so no score, move or line changes. What does read it: `fen`, the
board print, and `tools/datagen.cpp`'s `sampled_ply`. A `position fen ... b ... 65535 moves <a black move>` therefore
leaves a board whose `fen` ends in 0, a fullmove number `load_FEN` refuses ("Fullmove number can't be less then 1").
S353 keeps 65535 loadable, the field's largest, so the wrap is the same before and after it; S353's choice does not
create it and its `excludes:` keeps it out.

No game reaches move 65535 (`POSITION_MAX_PLIES` bounds a `moves` list at 4871 plies), so the input is a FEN no game
produces. Filler under DEC-171, behind the next strength step.
