id:         S425
goal:       the files of `.tuning/coord/S119_files` and `.tuning/coord/S101` that are not binaries are in the owner's archive, by S358's procedure, so both units can become removal candidates on a later ruling (DEC-414)
accepts:    (1) each archive is built under `.tuning/`, read whole (`xz -t`), its members held to a manifest, its `.sha256` checked there, then moved into the owner's folder and checked again in place, as S358 and S406 did; (2) the folder's listing before and after differs only by the new names; (3) the table then reads both units as archived whole but for their binaries; (4) nothing is deleted from `.tuning/` or from the folder
touches:    adocs/data/
excludes:   any removal; a new rule in the table; a bundle in place of `guards_clone/.git`
decisions:  DEC-414, DEC-401, DEC-235
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185): 2026-12-17 13:04 in `chesso-s425` on `d838b47b`
done:       2026-12-17 -- two archives added to the owner's folder by S358's procedure, nothing deleted from `.tuning/` or the folder: `chesso_S119_files_rest_2026-10-12.tar.xz`, 4782 members, and `chesso_S101_coord_rest_2026-11-01.tar.xz`, 9782 members, each built under `.tuning/`, `xz -t` and `sha256sum -c` there, its member list equal to its manifest, extracted whole with every file equal by sha256 to its source, then moved and checked again in place; the folder's listing gained the four new names and nothing else; the table on this tree reads both units `archived whole`, binaries apart (A2), neither held nor open; the committed table and candidates file are not re-derived, their header carrying the folder's path; no `src/` change, so no bench, Debug self-play or `tools/mutation_check.py` owed; `DEV_MANUAL.md` and `MANUAL.md` checked, no change; no step filed; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

## Why

The two units hold 4782 and 9782 files that are not binaries, 33.5 MB and 317.4 MB, which no archive holds, so no
ruling on readings can make them candidates. The owner chose to archive them (DEC-414, S406's option (ii)).

## Order and price

Filler (DEC-171), with S424. About 351 MB more in the owner's folder; minutes of machine.

## As built, 2026-12-17 13:04 to 13:20, in the worktree at `d838b47b`

**The manifests.** Taken by the table's own functions, `holdings` and `is_binary`, from this tree's
`S358_archive_table.py`: every regular file of the unit that no archive holds and that is not a binary by its first
bytes, inside a tree or not. That is the table's `unheld_other`, which `status_of` reads; `--manifest` would leave a
tree's files out (`is_tree`) and so could not meet accept (3). `coord/S119_files`: 4782 files, 33543446 bytes, its
142 binaries (122377784 bytes) left out. `coord/S101`: 9782 files, 317431319 bytes, `guards_clone/.git` among them as
plain files and no bundle, its 113 binaries (123773006 bytes) left out. Both counts are S406's and this step's. No
symlink or special file in either unit; 40 and 27 empty directories, which an archive of files does not restore.
Members are named from `.tuning/`'s top, in sorted order.

**The archives**, 13:07:10 to 13:09:26, on one thread (`xz -T1 -6` at `nice -n 19` and `ionice -c3`), the compile
lock present and left alone. Estimate stated first: 3 to 8 minutes from S358's rate; it took 2 min 16 s.

| archive | bytes | members | raw bytes | sha256 |
|---|---:|---:|---:|---|
| `chesso_S119_files_rest_2026-10-12.tar.xz` | 9768324 | 4782 | 33543446 | `5100671ba1cd88282fc85d491ceea37a5399a2c3f24e3e7d1e092aeac7d407ec` |
| `chesso_S101_coord_rest_2026-11-01.tar.xz` | 254073724 | 9782 | 317431319 | `66927f96a9ca53818f6e865c4c5498f0e0d7af4c2301c657fa02da7a7e91daa5` |

Named as S358 named `coord/S152`'s rest, dated as each unit's first archive. Each was built under `.tuning/`, passed
`xz -t` and `sha256sum -c` there, and its `tar -t` list equals its manifest in order. Each was then extracted whole
into an empty scratch directory: as many files as members, nothing else, every file's sha256 equal to its source's.
The extraction was removed. Then `mv -n` of the archive and then the sidecar, one rename on one filesystem (the
device checked first), and `sha256sum -c` and `xz -t` again inside the folder.

**The listings.** The folder held 330 entries before and 334 after. The difference is the two archives and their
sidecars; no line of before is lost or changed (size, last write, name). The two units, listed file by file with
size and last write, 25373 lines, are identical before and after.

**The reading**, 13:10:22 to 13:13:20, and 13:15:52 to 13:19:13 on this text, the same: from this worktree with
this file staged in `plan_done/`, by a driver that writes both outputs as `main()` does (S424's), with `--rulings
S424_rulings.tsv`, on the workstation's `.tuning/` and the owner's folder (166 archives, 1899.7 MB, every sidecar
passing):

| unit | MB | files | step | state | records | read by | held MB | status |
|---|---:|---:|---|---|---:|---:|---:|---|
| coord/S101 | 1043.0 | 13941 | S101 | done | 8 | 1 | 879.0 | archived whole |
| coord/S119_files | 828.1 | 9940 | S119 | done | 6 | 0 | 671.9 | archived whole |

Held 13828 and 9798 files; 113 and 142 binaries apart; no other file unheld; no hold, S347's read released by
DEC-414; not open. The candidates' A2 grows from 4 units to 6, 2580414464 bytes; A1 does not move. Against S424's
reading of 10:43 no other unit's status moved.

**The hold rules and this file.** `step_of` takes the step from the unit's own name, S101 and S119, both done, so
this step's state does not enter there. `open_namers` holds a unit `open` while any tracked file under
`plan_current/` or `plan_todo/` names it: S424's reading has both units `open`, "named by open S425". So the units'
names stand in this file alone, and it went from `plan_todo/` straight to `plan_done/` before the reading, never
through `plan_current/`. The scratch folder of this step reads `not a run`.

**Not re-derived**: `S358_archive_table.txt` and `S358_removal_candidates.txt`. `render` and `render_candidates`
print the folder's absolute path in their header (`ARCHIVE`), and that path stays out of tracked files. S424's
reading stays the committed one, with these two units `open`; this reading's outputs are in the hand-back.
