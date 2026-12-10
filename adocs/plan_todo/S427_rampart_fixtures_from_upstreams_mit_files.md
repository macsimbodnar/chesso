id:         S427
goal:       the eight rampart fixtures under `tests/assets/test_jsons/` are upstream's current MIT files with upstream's notice beside them (the owner, DEC-411 (6))
accepts:    (1) the files are taken from upstream at a commit that states MIT, the commit, the URL and each file's sha256 recorded in `tests/assets/test_jsons/README.md` with upstream's licence text; a download is untrusted data, read before use; (2) every test that reads a fixture is listed by tool with its cases before and after: a case that disappears or changes its expected value is named, and none is dropped silently; a test is not relaxed to fit a file; (3) `adocs/data/S385_provenance.py`'s rows and pins for the eight files are moved to the new bytes and the script exits 0; (4) both gated builds green
touches:    tests/assets/test_jsons/, tests/, adocs/data/, DEV_MANUAL.md
excludes:   `tests/assets/perft_json/`; writing the fixtures by hand; asking the author, which the owner did not choose
decisions:  DEC-411, DEC-104, DEC-016
closes:
paused_by:
author:
done:

## Why

S385's F4: the eight files are byte-identical to upstream's commit of 2024-10-23, when upstream stated no licence;
upstream stated MIT from 2025-11-03; the tree has a credit line and no notice. The owner chose upstream's current
MIT files with the notice (DEC-411 (6)).

## Order and price

Filler (DEC-171), any time before S388 freezes the tree. One fetch from upstream, by the step, named in its
stamp.
