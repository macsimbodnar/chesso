id:         S461
goal:       `pgn_to_positions` writes a promotion's long-algebraic column with its piece letter, `a7a8q`, as UCI does
accepts:    (1) a promotion and an under-promotion through `pgn_to_positions` print `a7a8q` and `a7a8n` in the third column, held by a case in `tests/test_make_book_tools.sh`; (2) every reader of that column in the tree is read and shown unaffected or changed with it; (3) `DEV_MANUAL.md`'s "Analyse a game" and the tool's header comment say what the column holds
touches:    tools/pgn_to_positions.cpp, tests/test_make_book_tools.sh, DEV_MANUAL.md
excludes:   the SAN parser, which is S348's; the other columns
decisions:  DEC-171, DEC-023
closes:
blocks:
paused_by:
author:
done:

## Why

Found while doing S348, by reading `tools/pgn_to_positions.cpp`: the third column is built as
`index_to_str(MOVE_FROM(move)) + index_to_str(MOVE_TO(move))`, so `a8=Q` and `a8=N` both print `a7a8`. The file's
header calls the column `lan`. One reader in the tree compares it, `adocs/data/S348_replay.py`, and it already
takes the column with or without the letter; `tools/analyse_game.py`, `tools/error_profile.py` and
`adocs/data/S379_oracle.py` read it into a tuple and do not use it. So this is filler under DEC-171: tools, not
play, and no recorded number rests on it.
