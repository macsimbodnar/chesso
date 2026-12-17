id:         S424
goal:       S358's archive table reads the owner's rulings on finished readings from a tracked list, so the units DEC-414 releases become removal candidates by the table and not by hand
accepts:    (1) a tracked list under `adocs/data/` holds each ruling of DEC-414 as S406's `adocs/data/S406_rulings.md` proposes it, a script and its unit per row, with the decision's id; (2) `adocs/data/S358_archive_table.py` reads the list: a hold whose every reason is a ruled-final reading is dropped, a unit with one kept holder stays held, and the table's output says which rule released a unit; (3) red first: a planted ruling for a script the list does not name, for a unit with a second holder and for `S124_adjudication.py` releases nothing, each seen by the table's self-test and a mutant it kills; (4) the candidates file is re-derived and shows the thirteen units of DEC-414 with the restore command for each; `coord/S101` only loses its hold; (5) nothing is removed by this step: a removal is the owner's second ruling on the re-derived list after a fresh `--verify` (DEC-401 (2))
amended:    2026-12-17, by the coordinator; the owner may reverse it. Accept (4) reads: the candidates file is re-derived and shows the units of DEC-414 that no later read holds, ten of the thirteen on this tree, each with its restore command; the three that `S348_replay.py` holds (S152's gauntlet, its second frame and S375's extension) stay held and are named in the candidates file's held part with that reason, and the owner is asked about them together with the list itself, his second ruling under DEC-401 (2). No line for `S348_replay.py` goes into `S424_rulings.tsv`
touches:    adocs/data/, tests/, DEV_MANUAL.md
excludes:   any removal from `.tuning/` or from the owner's archive; the two tree units' files, which S425 archives
decisions:  DEC-414, DEC-401, DEC-403, DEC-235
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: part one written 2026-12-17 on `0da50a7f` in `chesso-s424`
done:       2026-12-17 -- on `eb042c43` with this tree (`chesso-s424`): the list, 23 rulings of DEC-414; the rule in `S358_archive_table.py`, `--rulings`; self-test 161 checks, five red first on a no-op release; the three plants release nothing, each killing its own cuts; cuts L01 to L21, 195 of 195 killed; accept (4) as amended met by one cold pass under the machine's lock, 10:39 to 10:43, `EXPECT-OK`: ten units released, 1593024512 bytes, each with its restore; the three `S348_replay.py` reads held with that reason; no `--verify`, nothing removed; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no `src/` change, so no bench, Debug self-play or `tools/mutation_check.py` owed; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change; no step filed

## Why

S406 found fifteen units in `.tuning/` held only by a tracked script's read of them, and proposed which readings
are finished. The owner ruled them final on 2026-12-10 (DEC-414). The table does not read rulings yet, so until it
does nothing moves; S406 named this step and left it unfiled until his answer.

## Order and price

Filler (DEC-171), before S419's disk step uses the candidates list. Agent work and minutes of machine.

## Part one, 2026-12-17 09:20 to 09:36, on `0da50a7f`: the list and the rule built, stopped at accept (4)

**Stopped.** Accept (4) cannot be met as written. On the workstation's tree the table with the list releases ten of
DEC-414's thirteen units, not thirteen: `adocs/data/S348_replay.py`, landed today with S348, reads three of them
through its committed output `S348_replay.txt`, whose `PGN` lines name the gauntlet, its second frame and S375's
extension (S152's and S375's runs). DEC-414 rules no reading of S348's, so by the step's own rule those three stay
held. Nothing in this part is weakened to reach thirteen; the candidates file is not re-derived, no `--verify` ran,
nothing was removed. What is owed: the owner's ruling on `S348_replay.py`'s read (a line in the list with its
decision), then the re-derivation and this step's close.

**The list**, `adocs/data/S424_rulings.tsv`: 23 lines, one per script and unit as `S406_rulings.md` proposes them,
every one `final` with DEC-414 but `S124_adjudication.py`, `kept`; the five links in S152's folder as one line,
`links from coord/S152`. Accept (1) holds.

**The rule**, in `adocs/data/S358_archive_table.py`: `--rulings FILE`, `read_rulings`, `holder_of` and `release`, a
dozen lines and their output. A hold is released whole or not at all: only when every reason is a read or a link a
`final` line names for that exact unit and no `kept` line names the same pair. A hold-list line has no holder, so it
always stays; `open` and `marker` are not holds and stand. The unit's section, its candidate block and, for a unit
released but no candidate, its line among the others print each released reason with its decision; the header
names the list. A line that is not one ruling stops the table. Accept (2) holds.

**Red first, plants and cuts.** Ten checks in a tree of their own, so no earlier check moved: 161, 0 failures. Red:
with `release` a no-op the five positive checks fail and the three plants pass, as they must. The plants: a ruling
for a script that does not read the unit; a unit with a second holder, a reader no ruling names, or a hold-list line;
`S124_adjudication.py` `kept` under a planted `final` line for the same pair. Cuts L01 to L21 in
`S358_script_mutants.py`, 195 of 195 killed in 75 s, `--jobs 1`, from copies in the scratch folder; each plant
kills its own cuts, L01 the first, L02 and L06 the second, L03 and L04 the third. The 174 older rows read the same
first failure, each 14 git processes higher. Accept (3) holds.

**What the table can write, read before it ran on the real folders.** Outside the self-test: the `--cache` file
alone, through a `.tmp` and `os.replace`, and only when `--cache` is given; tar opened `r|xz`; git `ls-files`,
`log` and `rev-parse`; stdout and stderr. No delete, move or rename of anything else. The new code reads the
list and writes nothing. The self-test writes only through its `inside()` guard under its temporary directory.

**The reading on the real tree**, 09:32, a light one: the hold list, the reads, the links and the open state of
the fifteen units by the script's own functions, with no archive opened, no file hashed and no `--cache`. Released:
S347's six, S258's two, S380's and S335's folders, the S296 SPRT and the S267 gauntlet with its five links. Held:
the three S348 reads, and S124's part A run by the kept ruling. `coord/S101` is released and reads `open`, named
by S425's step file, so it only loses its hold, as accept (4) says. The ten would be candidates once the archive
is read; that reading is the re-derivation, not taken.

**Docs.** `DEV_MANUAL.md`'s archive section: the command takes `--rulings`, a paragraph on rulings, the `hold` row
and the cut count. `adocs/data/README.md`: the script's, the hold list's and the cut table's rows, and a row for the
list. `tests/CMakeLists.txt`: the comment's 161 checks, rewrapped; no ctest entry added, 121 in a build.
`MANUAL.md` checked: it does not describe the archive table, so no change.

## Part two, 2026-12-17 09:38 to 10:46, on `eb042c43`: accept (4) as amended

The coordinator amended accept (4) (header, `amended:`), and part one's list and rule were accepted as they stand.
The worktree moved onto `eb042c43`, whose tree is `0da50a7f`'s; the staged diff did not change.

**The pass.** It reads every archive of the owner's folder whole (164, 1635.9 MB), takes du over `.tuning/` and
hashes each file whose size an archive member has. No `--cache` of an earlier run existed, so it ran cold; S358 read
135 archives cold in 3 min 30 s. One driver waited for the machine's lock, took it with `set -C` at 10:39:06, ran
one `build_rows` and both renders as `main()` writes them, and released the lock at 10:43:14 (248 s, load 1.1 to
1.3); its log ends `S424-P2 RUN-DONE`. It wrote only into the scratch folder: the two outputs, its cache and its
checks. The expected units were written into the driver before it ran, and it read `EXPECT-OK`: the nine A1 and one
A2 units of DEC-414 are candidates with their released lines, 1593024512 bytes; the three `S348_replay.py` reads
are `hold` with that reason; S124's part A run is `hold` under its kept ruling; S101's folder is released and
`open`, S425 naming it.

**The files.** `S358_removal_candidates.txt` and `S358_archive_table.txt` are replaced in place by this reading,
as S406 replaced S358's: each is the table's dated output under a name the table reads as no record, and the
earlier readings are in git at S406's and S358's commits. The candidates file holds a restore command for each of
the ten and names the three held units with their reason. Its other 13 candidates are S358's A1 and A2 of
2026-12-06 line for line, ten runs and three SPSA lanes held but for their `engine.snapshot`, candidates since
S358's reading and named by no ruling of this step. The table also reads ten units of closed steps' `coord/`
scratch, five `archived in part` and five `no record`, that S406's reading did not have; they are DEC-409 (7)'s
class and outside this step.

**The owner's second ruling** (DEC-401 (2)) is the coordinator's to put, on the list as re-derived: every candidate
with its size, the three held units and why, and the restore.
