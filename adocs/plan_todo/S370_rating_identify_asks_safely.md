id:         S370
goal:       `rating.sh`'s `identify()`, and S152's `ask_id` and its `options.txt` capture, send `quit` only after the engine has answered `uci`, so an engine that exits on a `quit` already in its input is identified instead of refused
accepts:    (1) `tests/test_rating_script.sh` gains a stub engine that, as Asymptote 0.8 and Daydreamer 2.0.0-pre2 did on 2026-12-02, exits without answering when `quit` is in its input together with `uci`, and answers in full when `quit` comes later: seen red first on today's `identify()` (the run refuses with "printed no 'id name' line within 5s of 'uci'"), green after; the stubs that answer at once still pass, and a stub that never exits on `quit` (Blunder 8.5.5's habit) is still identified inside the 5-s bound; (2) `adocs/data/S152_reading.sh` asks the same way in `ask_id` and in the `options.txt` capture, and `check probe` on that stub identifies it (by hand, recorded in the stamp: the script has no suite test); (3) the `fastchess` command line `rating.sh` issues is byte-identical before and after, shown by a diff in the test's sandbox, and the step states what DEC-143's words give for a change to the identity check alone (below) and stops for the coordinator's ruling on the A/A; (4) `references.tsv`'s header sentence on what `identify()` sends and `DEV_MANUAL.md`'s "Every engine is asked `uci`" paragraph say what it sends now; both gated builds green
touches:    rating.sh, tests/test_rating_script.sh, adocs/data/S152_reading.sh, references.tsv (its header only), DEV_MANUAL.md
excludes:   anything about how games are played -- pairings, control, Hash, adjudication, book, concurrency; `fastchess.sh`'s identity check and `tools/spsa_driver.py`'s, which ask only chesso builds, and chesso answers `uci` before it reads the `quit` behind it; the anchor set and S152's admission of anchors, which DEC-383 closed with the slot below the mark empty; starting before S152's last run has ended
decisions:  DEC-143, DEC-171, DEC-369, DEC-382, DEC-383
closes:     <!-- none: found by S152's install, 2026-12-02, not by an audit -->
blocks:
paused_by:
author:
done:

## Why

S152's install on 2026-12-02 (its step file, "Installed and smoked") found two candidate anchors, Asymptote 0.8
and Daydreamer 2.0.0-pre2, that print nothing to `printf 'uci\nquit\n'`: each acts on the `quit` already in its
input before it answers. With `quit` sent 0.05 s later (Asymptote) or 0.2 s later (Daydreamer) both answer in full,
and Asymptote played 8 clean games under fastchess, which waits for `uciok`. `rating.sh` `identify` sends both lines
at once, so with it as it stands every rated run would refuse such an engine before a game.
`adocs/data/S152_reading.sh` `ask_id` asks the same way on purpose, so that a probe refuses what `rating.sh` would.
TOOLCHAIN.md "The chess oracle, and the one way to ask it that lies" bans this form for `go`: the same race reaches
`uci`. DEC-383 kept S152's rule as written, so neither engine was admitted. The defect is the tool's.

**Reach (DEC-171).** Not in play: fastchess drives every game and waits for `uciok`. The defect can only refuse a
run before its first game, never move a score, a move or a line, and every anchor in `references.tsv` answers today's
form or no rated run would start. So it is a filler step behind the next strength step, and it is named as an open
defect in S152's pre-registration. It does not start before S152's last run ends: no commit lands from the claim's
launch to the second control's end (DEC-369 (7)), and `S152_reading.sh` pins `rating.sh` to `HEAD`.

## DEC-143's question, what its words give

DEC-143: "A fixed-rounds A/A of 1000 games is taken after every change to the harness -- fastchess version, book,
adjudication, machine". The identity check is none of the four it names. It runs before fastchess starts and passes
nothing to it. S349 changed the same script's identity check, showed by a diff of the fastchess command line that
nothing about play moved, and owed no A/A (its accepts (5)). Read with that precedent, the words owe none if the diff
in accepts (3) shows the command unchanged. The coordinator rules.

## How, for the implementer

TOOLCHAIN.md's second safe form is a pipe that sends `quit` after a pause. A fixed pause costs its length per
engine, ten engines a run. Reading until `uciok` and then sending `quit` costs nothing when the engine is quick. The
choice is the implementer's, stated with its cost. The 5-s bound stays. The `|| true` in `identify()` stays for the
reason its comment gives: Blunder 8.5.5 does not exit on `quit`, so `timeout` returns 124 on a probe that succeeded.
