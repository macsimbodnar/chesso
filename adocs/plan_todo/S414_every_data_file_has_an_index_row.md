id:         S414
goal:       every file under `adocs/data/` is named by a row of `adocs/data/README.md`, so the index the directory keeps is whole before the version (S385's F13)
accepts:    (1) a standard-library check, run at the step and its output quoted in the stamp, lists no file under `adocs/data/` other than `README.md` that no first cell of the README's table names, a directory's row counting for the files under it; S385 read 106 such files on `7f54092`, all named for a step, and the step re-reads the count on the tree it starts on; (2) each new row says what the file is, from the step file that produced it and from the file itself; where neither says, the row says that and no more; (3) no existing row is edited and no data file is touched; (4) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked; no `src/` change
touches:    adocs/data/README.md
excludes:   registering the check in the suite, which would make every later commit that adds a data file answer to it and is a decision of its own; editing, moving or deleting any file under `adocs/data/`
decisions:  DEC-392
closes:
paused_by:
author:
done:

## Why

S385's F13: 106 files under `adocs/data/` have no row in the directory's index. Each is named for its step, so its
origin is not in doubt, but the index is what a reader of the released tree opens to learn what a file is, and a
tenth of the files it cannot answer for is a gap the version would ship.

## Order and price

Before S392. Agent work only: about a hundred rows read from step files, no machine beyond the TESTS gate. With
S412 and S413, in any order.
