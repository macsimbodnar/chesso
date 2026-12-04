id:         S390
goal:       `MANUAL.md` opens with the release's notes: what 1.0.0 is, the engine commit and bench, its rating as recorded with its coverage sentence, its known limitations, and what phase one carried to phase three (DEC-392 (4))
accepts:    (1) a section at the top of `MANUAL.md`, before "Install", headed with the version; `README.md` untouched (the owner's, DOCS); (2) the build: the notes say which build each quoted rating was read on -- `rating.sh`'s plain Release build, `build/src/chesso` at `-march=native`, for DEC-389's and for S389's -- that the binaries shipped are `build_release.sh`'s profile-guided ones, another build, and quote S366's measured speed ratio of each shipped binary to the plain Release build with its interval and its record's path; nothing in the notes claims a rating for a binary that was not rated; (3) the engine: the commit S388 froze (the last to touch `src/`, `cmake/` or `CMakeLists.txt`), its bench total, and the statement that the commit S392 tags differs from it in documents only, with the `git diff --quiet` command S392 runs to show it; (4) the rating, quoted from its record and rounded no further: on an H1 of S126, S389's readings at both controls with their coverage sentence, and DEC-389's beside them as the reading of the engine before the refit; on H0 or no verdict, DEC-389's -- R 3045.69, h 22.52, R - h 3023.17 at 10+0.2; R 3044.32, h 14.41, R - h 3029.91 at 30+0.6; sixteen anchors -- with its coverage sentence as DEC-389 (2) states it, and the identity that lets it stand for the release: bench 4586026 and `tools/search_bench.py`'s node counts and best moves identical to `0178dd8`'s, shown by the command; S152's claim named as what it is, met by DEC-258 (1) and not certain by DEC-385; (5) the known limitations, each traced to its record: the won elementary endings the engine still draws, with the conversion rates S369's record and DEC-381 hold for bishop and knight, queen against rook and rook and pawn against rook, and S129 carried (DEC-392 (2)); one thread; no pondering, MultiPV, Chess960 or contempt (DEC-138) and no mate search (`go mate N` is accepted, ignored and searched normally, carried by DEC-394); `Hash` as S393 leaves it; the mate-distance and mate-line entries as `MANUAL.md` states them after S386; the reported score's reliability as S028 measured it on 2026-08-11, dated, with the refits since that it predates, and the re-measurement named as carried (DEC-394, part IV); and **the short-mate-line count closed here**: the `Incomplete mating PV` warnings `-check-mate-pvs` prints, counted per side in S126's SPRT log (`adocs/data/` under S126's record) with the distinct searches they come from, the release engine's side named -- the candidate's on an H1, the reference's on H0 -- by a script committed beside the count, the same instrument as S202's census and `DEV_MANUAL.md`'s table, read over the log's own game count and per 3000 games beside it; (6) what is carried out of phase one, by name, as DEC-394 records it, and the dormant evaluation terms (DEC-392 (3)); (7) the provenance statement, from S385's table; (8) every figure carries the file or decision it comes from; `tests/test_uci_surface.cpp`'s cases that read `MANUAL.md` green; `DEV_MANUAL.md` checked
touches:    MANUAL.md, DEV_MANUAL.md, adocs/plan_todo/S390_release_notes_at_the_top_of_the_manual.md
excludes:   `README.md`; a figure computed for the notes rather than quoted from a record or counted by a committed script from a committed log; any chess judgement (CHESS rule); a new game or engine run
decisions:  DEC-017, DEC-138, DEC-251, DEC-258, DEC-381, DEC-385, DEC-389, DEC-392, DEC-394
closes:
paused_by:
author:
done:

## Why

DEC-392 (4): the notes are a section at the top of `MANUAL.md`, the user manual agents keep, because `README.md` is
the owner's. The readings were taken on `rating.sh`'s plain Release build and what ships is `build_release.sh`'s
profile-guided binaries (`MANUAL.md`: `bmi2` is what gets played on a rating list), so the notes say which build was
rated and how fast the shipped ones are against it (the coordinator's ruling of 2026-12-04, DEC-394). S202 left a
short-mate-line count owed since 2026-10-04; every SPRT since S145 runs `-check-mate-pvs`, so S126's own log holds
the count for the release engine at no machine cost. DEC-390 (5): the coverage sentence binds wherever the verdict is stated, and the notes are the place a
reader outside the project meets it first.

## Order and price

After S389 on an H1, or after S388 and S366 on H0; before S391 and S392. Agent work only, no machine.
