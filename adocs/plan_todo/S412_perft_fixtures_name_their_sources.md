id:         S412
goal:       `tests/assets/perft_json/` states where each file's positions and counts come from, beside the files (S385's F6)
accepts:    (1) a `README.md` in the directory names, per fixture, the source S385's F6 records and what that source states of its terms, each re-read at the step with its URL and the date read: the Chess Programming Wiki's Perft Results page for `perft.json` and `debug_perft.json`, and the TalkChess post F6 names for `talkchess_perft.json`; where a source states no terms the README says that and no more; (2) it says which counts this project re-derived itself and how: the 2026-08-14 re-derivation with a Stockfish binary covered the 56 counts of `perft.json` and `talkchess_perft.json` only, so a reader knows which numbers rest on a source and which on a run made here; (3) the three fixtures are byte-identical before and after; (4) `adocs/data/S385_provenance.py` gains a row for the README and exits 0 on the step's own commit, its table re-written; (5) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked; no `src/` change
touches:    tests/assets/perft_json/README.md (new), adocs/data/S385_provenance.py, adocs/data/S385_provenance.tsv
excludes:   changing a fixture; deciding whether a source's terms are adequate, which is the owner's (S385's excludes); re-deriving `debug_perft.json`'s counts, a step of its own if it is wanted
decisions:  DEC-016, DEC-142
closes:
paused_by:
author:
done:

## Why

S385's F6: the three perft fixtures name no source in the tree. The reading traced them, with the terms each source
states, and wrote the trace into its own step file. The release ships the fixtures, and a reader of the tree should
find their origin beside them and not in an audit.

## Order and price

Before S392, which needs every finding of S385 closed or decided. Agent work; the only machine time is the TESTS
gate. With S413 and S414, in any order.
