id:         S358
goal:       every finished run under `.tuning/` that a record names is in the owner's archive under DEC-235, verified, and the owner is shown what may then leave the working disk and what it frees
accepts:    (1) a table, committed under `adocs/data/` and produced by a script beside it: every directory under `.tuning/` over 100 MB, its size, the step and record that name it, and whether an archive of it exists in the owner's folder with a `.sha256` that checks; (2) each run a record names and no archive holds is archived as a `tar.xz` with a `.sha256` sidecar, built under `.tuning/`, `xz -t` and `sha256sum -c` passed, then moved into the archive folder, never built in place; (3) **nothing is deleted by the step**: the list of what is now safe to remove, with the bytes each frees, goes to the owner as a question in DEC-265's form, and a corpus or pool an open step reads (S126's, by DEC-371) is on no such list; (4) `DEV_MANUAL.md` says how a finished run is archived, traced to the script; no `src/` change
touches:    adocs/data/, DEV_MANUAL.md, tools/ (one script, if the table needs it); tests/CMakeLists.txt (the script's self-test, added 2026-12-06: the table holds logic a mutant can break)
excludes:   deleting anything; changing where `fastchess.sh` or `rating.sh` write; the corpora themselves: DEC-372 (4) keeps corpora small until a first net's verdict and asks the owner for a disk then, and no corpus is archived, moved or listed for removal by this step
decisions:  DEC-235, DEC-265, DEC-372
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent briefed by the coordinator, 2026-12-06 07:26
done:       2026-12-06 14:41 CET, by the implementer in /home/max/ws/chesso-s358 at 0614a37, round seven, wording only, after the sixth fast check's notes 1, 3 and 4 (it read round six fit to commit, no finding); round six after the fifth fast check's J1 to J4 (it read round five not fit to commit on J1). (1) adocs/data/S358_archive_table.txt and adocs/data/S358_removal_candidates.txt are round five's one reading, 13:05, kept byte for byte: both started in the same second from a clone at 49af12c with that tree staged (S406's file among it), against the main tree's .tuning/: 43 units, 29 hold (40595.1 MB; 15 of them, 3351924736 bytes, held only by a tracked script's read or a symlink), 13 archived whole (1933.2 MB), coord/S119_files open, named by open S406 (archived in part without it); section 2 gives the 2301 entries under the threshold with the record naming each; 135 archives, every sidecar passing. Rounds six and seven change nothing that reading reads: every top-level definition of the script but self_test is round five's syntax tree (97 of 97 besides self_test), round seven's script with its docstrings stripped is round six's whole, the script's own files and this one are excluded, and DEV_MANUAL.md, adocs/data/README.md and tests/CMakeLists.txt name the same entries as in the reading's clone. adocs/plan.md, adocs/status.md and adocs/decisions.md are no record. (2) 81 archives in the step, 16 in round one (368245756 bytes) and 65 in round two (267333488 bytes: every finished run under the threshold that a record names, one archive per step), none in rounds three to seven, each built under .tuning/s358_build/, xz -t, sha256sum -c, member list equal to its manifest, a spot-extract equal by sha256, moved archive then sidecar, sha256sum -c inside the folder; the 70 older archives unchanged by sha256; evidence in the hand-back's S358_checks.txt, S358_v2_checks.txt, S358_v3_checks.txt, S358_v5_checks.txt, S358_v6_checks.txt and S358_v7_checks.txt. Not archived, by the brief's classes: 51 runs no record names (413.3 MB) and 1890 entries that are not runs (458.4 MB). (3) Nothing deleted but the step's build folder, once in each round that had one, after its archives checked inside the folder; rounds four to seven wrote nothing under the main tree's .tuning/ but their hand-backs, and the scratch folder of rounds six and seven under the worktree's .tuning/ is their own. The question in DEC-265's form is section (3) above, its list adocs/data/S358_removal_candidates.txt (A1 10 units, 1419927552 bytes in 8 archives; A2 3 units, 513224704 bytes), each unit with the tracked files that name it and its restore command, one per archive, each by its archive's form; --verify passed on all 13 at 10:24 to 10:28 without the cache, with round five's script from the reading's cache at 13:06:15 to 13:06:32, and in the fifth fast check without the cache at 13:21 to 13:23. (4) DEV_MANUAL's "Archive a finished run, and what may then leave the disk", round six adding where the self-test's git runs, the runner's decoy and what neither holds (a double cut), round seven the four forms the path refusal holds for and the new name under the test's link it lets through; its .tuning/ layout row; MANUAL.md checked, no change; no src/ change. (5) Round six: the self-test's working directory is its temporary directory while it runs; its own git calls run there whatever the process's working directory and refuse, before git starts, a path argument outside it in four forms (absolute, after --option=, climbing, an existing name), a new name under the test's link up not (only an added call makes one, no cut can, and it reaches TMPDIR's top); GIT_CEILING_DIRECTORIES at its parent stops git's search for a repository, for the test's calls and the script's; the guard refuses a ceiling other than that or a PATH other than the caller's (J1, J4 F3); adocs/status.md.orig still read as a record (J4 F2); the claims J2 named say what is enforced and name a double cut as not held (J3). The runner runs the uncut test first, which must pass, move nothing and start git through its counter, then every cut inside a decoy repository of its own, its working directory and TMPDIR inside the decoy, and reports a moved HEAD, index, status or .git. (6) Round seven, wording only: the nine statements of the path refusal name its four forms and the new name under the test's link it lets through (note 1); what is not held adds a path inside a -c name=value value, an env= keyword passed to git() and the runner's decoy not watching TMPDIR's top (notes 1, 3); 97 of 97 besides self_test (note 4). Its script is round six's syntax tree with docstrings stripped, every definition with self_test; the runner's bytes are round six's and no anchor moved; the runner re-run only because its table's header carries the script's sha256, every other line of it byte for byte round six's. TESTS: round six's tree, both builds 83 of 83 fast, none skipped, and the format check, rc 0, under unshare with nice -n 19, 13:59:16 to 14:13:50 (load 2.3 to 9.6); round seven's tree goes through the coordinator's gate in both builds before the commit; the prose checks run again after this stamp; test_s358_archive_table 148 checks, run again in round seven; 166 single-site cuts in adocs/data/S358_script_mutants.py all killed (S358_script_mutants.txt, round seven's run 14:39:26 to 14:39:50, round six's 14:14:04 to 14:14:19), none moving its home, its trap or its decoy; the fifth fast check's D1 to D3 among them die where git finds no repository, and on round five's script the same runner shows each moving its decoy and F3 surviving with git 0; every cut run in a scratch folder under the worktree's .tuning/, in a private user and mount namespace with the main checkout read-only and its .git under an empty tmpfs, HOME and the working directory at scratch; round six's strace over the uncut self-test there: no write of any of its 26 processes outside TMPDIR, no path relative to the working directory, no program but python and git; the user's ~/.gitconfig and the main checkout (clean at 49af12c) unchanged across rounds six and seven. Deviations, stated above: accept (2) read without a size bound; round one's choice not to archive a console adocs/data/ carries withdrawn. The diff against 0614a37 deletes 18 lines, all of them the old plan_todo step file. 10:56, on the coordinator's addition: S406 filed (adocs/plan_todo/S406_what_s358_left_held_or_unnamed_is_settled.md) for what the step leaves held or unnamed -- (a) the trees in coord/S119_files and coord/S101, (b) the 15 units held only by a read or a link, (c) the 51 runs no record names; it names none of A1's or A2's units; nothing else moved

## Why

DEC-372 (4), from the proposal's storage choice (`adocs/past_the_mark_proposal.md`, section 7, C5 (b)): the
working disk stood at 98 % with 11 GB free on 2026-12-01, a regeneration of S122's corpus needs about 12.5 GB, and
`.tuning/` holds finished runs whose records are already in the tree. Archiving is the reversible half; removal
is the owner's.

## As built, 2026-12-06, in six rounds

Round one (07:26 to 07:51) built the table and 16 archives. The independent fast check
(`.tuning/coord/S358/S358_review.md`) read it as not fit to commit: four removal candidates were fixed inputs of
tracked scripts (F1), `archived` did not mean every file held (F2), 20 of 25 cuts of the script survived its test
(F3), the question's recommendation contradicted its own risk and its list was not in the tree (F4, F5), accept (2)
had been narrowed to units over 100 MB without saying so (F6), a restore loses empty directories and a held folder
links into a candidate (F7), and ten figures and wordings were wrong (F8). Round two (to 09:27) answered them and
built 65 more archives. The second fast check (`.tuning/coord/S358/S358_review2.md`) read it as not fit to commit on
one missed reader: `adocs/data/S258_reread.py` opens `<out>/games.pgn` for each run of its fixed `RUNS` list, the
`out` taken from the run's tracked `adocs/data/<run>_sprt_pairs.txt`, and two A1 units were among them (G1); three
cuts survived the test (G2), a sentence round two withdrew was still in the manual (G3), figures and the README
wanted wording (G4), a test was reported as a reader of the real `s380` (G5), a reading given its run as an
argument is invisible to any search (G6), the self-test's git read the user's configuration (G7), and `--verify
./unit` was not `--verify unit` (G8). Round three (to 10:45) answered them. The third fast check
(`.tuning/coord/S358/S358_review3.md`) read it as fit to commit, with seven findings none of which blocked: a unit
reached through a symlink that leaves `.tuning/` was taken by `--verify` (H1), and every archive was read before a
path was refused (H2); the self-test wrote its planted `.gitconfig` through `$HOME`, which an edit or a cut dropping
the planted home would turn into the user's own file (H3); the question named two of the three pair readings of its
candidates (H4); six of its eight cuts survived the test (H5); the candidates file ended with a blank line (H6); H7
noted S406's filing. Round four (to 11:40) answered H1 to H6. The fourth fast check
(`.tuning/coord/S358/S358_review4.md`) read it as not fit to commit on one finding: the self-test's git ran in the
caller's environment less every `GIT_*` variable, so a cut of that one loop let an inherited `GIT_DIR` take git's
writes out of the temporary directory (the reviewer's run of the runner's own T21 wrote two commits into a scratch
repository), and four statements claimed that no edit or cut could write outside (I1); a hard link's source was not
checked (I2); a path through a symlink that stays in `.tuning/` was taken, so the report could name `B/sub` while
removing it deletes part of `A` (I4); the table and the candidates file were two readings, both stale at the commit
that files S406 (I5, I6); S406's binary figures were not the table's (I7); and lines ran past 120 characters (I10).
I3, I8 and I9 found nothing to change. Round five (to 13:18) answered I1, I2, I4 to I7 and I10. The fifth fast
check (`.tuning/coord/S358/S358_review5.md`) read it as not fit to commit on one finding: the git guard held git's
environment but not where git runs, so a single cut that dropped the `-C` of the test's first `add` or `commit`, or
its first `init`, made git act on whatever repository held the working directory or TMPDIR; on a decoy, with the
owner's repository masked, the three moved its index or its HEAD (J1, D1 to D3), and the runner, run from the
checkout's root, and ctest, run in `build/tests`, both start the test inside the checkout. Three statements said more
than was enforced (J2); a double cut can reach a caller's `GIT_OBJECT_DIRECTORY` and `GIT_TEMPLATE_DIR` (J3); and of
its fresh cuts F2 (the views' exclusion unanchored at its end) survived, and F3 (the caller's PATH not passed)
survived and blinded the runner's git counter (J4). Round six answers J1, J2 and J4 and words J3 as a limit, and
what follows is the step after it. The sixth fast check (`.tuning/coord/S358/S358_review6.md`) read it fit to commit,
no finding, four notes; round seven, wording only, takes notes 1, 3 and 4 into the statements below. The table and the
candidates file are one reading, taken together at 13:05 from a clone at `49af12c` holding round five's tree, against
the main tree's `.tuning/`; round six changes nothing that reading reads (below). MB here is 1000000 bytes, throughout.
No archive was added in rounds three to six.

### (1) The table, its script, and what it sees

`adocs/data/S358_archive_table.py` (stdlib; `.tuning/` and the archive folder are arguments, so it runs on either
machine). **The entry**: a top-level entry of `.tuning/`, directory or loose file, except `coord/`, whose own entries
are entries in its place (it holds the hand-backs of many steps). Its size is du's, allocated blocks, each inode once,
no symlink followed: what removing it frees. Over 100000000 bytes it is a **unit**, section 1 of the table; every
other entry is in section 2 and is never a removal candidate.

**The record**: a tracked file or a commit message naming `.tuning/<entry>`, a path under it, a glob over it, its own
name as a token from ten characters (a period-separated run inside a token, so `s375_ext_10_0.2_20261203_125817`
is found and `S906_near.txt` does not name `S906_near`), or for `coord/S<nnn>_files` the `.tuning/coord/S<nnn>/` its
records were written with in a worktree. S358's own outputs and step file are no record, nor (round five, I5)
`adocs/plan.md`, `adocs/status.md` and `adocs/decisions.md`: the coordinator rewrites them at every close with lists
copied from step files, so a reading taken before the commit that rewrites them would be stale at it, and what they
copy, the step files hold. On today's tree at `49af12c` the exclusion moves no status and no candidate (below).

**The read** (F1, G1, G5). A tracked `*.py` or `*.sh` at the top level or under `adocs/data/`, `tools/` or `tests/`
reads an entry when its code names it by the record's rules. Code is, in Python, every string literal that is not a
docstring or another statement made of strings alone (`tokenize`, f-string text included), each literal alone and
those of one logical line joined by `/`, so `os.path.join(root, '.tuning', 's380', 'ledger.tsv')` names `s380`; in
shell, every line that is not a comment line. A test under `tests/` joins its paths under a planted root, so in a
test a literal names an entry only alone: `tests/test_s380_stage.py` reads a planted repository's `s380`, not the
real one (G5). A script also reads what a tracked `.txt`, `.tsv`, `.md`, `.csv` or `.json` **tied to it by name**
names, by the same rules or as a relative path through the entry. Two ties, one relationship (G1): the file beside it
with its stem, its output, which records the inputs it was given or walked (`S347_machine_hours.txt` names
`coord/S263_files/run_s263`; `S124_adjudication.txt` records the PGN paths `S124_adjudication.py` was handed, which
is how `sprt_s124_*` are held); and, in Python, a name the script makes by joining an element of a fixed list (a
bracketed display of string literals and commas alone) to a suffix written after an f-string field, after `+` or
after a leading `%s` or `{}`, found in the script's own directory or directly in `adocs/data/`: `S258_reread.py`'s
`RUNS` and `f'{run}_sprt_pairs.txt'` make `S097_v1_sprt_pairs.txt`, whose `out` line it opens. Neither tie proves
that the script opens a path the file records: the stem tie rests on an output recording what its script read, and
the list tie matches one script on this tree, `S258_reread.py`, which opens it. A file one whole literal names is not
tied, nor one two literals only concatenate to. That broader rule was measured over every entry and refused: it gives
106 more entries a reader, 22 of them units, among them two candidates on no real read, `rating_S240r2_20260927_093311`
through `S240_rating_report.txt` (`S267_gauntlet_reading.py` and `S380_causes.py` take its ratings rows and never
open the run) and `s375_ext_30_0.6_20261203_204017` through `S380_zero.txt`, made of `'S380_'` (a prefix test) and
`'zero.txt'` (a test's temporary file); and 67 entries through `adocs/data/README.md`, a literal of
`comment_study/transcripts.py`. No tracked shell script joins a list to a tracked file's name, so the join is read
in Python alone. A `.log` or `.out` beside a script is not a read: it is the console of the run the script started,
and fastchess's banner in it names the directory that run wrote (without this rule every SPRT directory read as held
by its own console). **What it cannot see** (G6): a path given at run time, as an argument (`S380_causes.py`'s
`--run`, `S105_pairs.py`'s PGN, `S267_bins.py`), from the environment or from a walk whose output is not tied to the
script; a script elsewhere (`.tuning/*.py`, `books/fetch_book.sh`: at `49af12c` none of the five names an entry of
`.tuning/` but those scripts), in another language, or untracked. For those the candidates file lists, per unit, the
tracked files that name it: `s375_ext_30_0.6_20261203_204017` is S380's `--run pooled30` input, recorded by sha256 in
`S380_zero.txt` and `S380_o.txt`, and both are on its list.

**The rule over every entry** (G1): the reads were taken by round two's script and by this one over the 2344 entries.
Round three adds `S258_reread.py` as a reader of exactly its ten runs, the two A1 units `sprt_s097_v1_20260921_045106`
and `sprt_s236_v2_20260923_180311` and eight entries under the threshold, and takes `tests/test_s380_stage.py` off
`s380`, which `S380_causes.py` and `S380_stage.sh` still hold; nothing else moves. Of the thirteen candidates left,
none has a reader.

**The link** (F7): a symlink anywhere under `.tuning/` that resolves into another entry holds that entry
(`coord/S152`'s five absolute links into `s267_gauntlet_20261201_070037`); one inside its own entry, or resolving
outside `.tuning/`, holds nothing.

**Held**: a regular file is held when an archive holds a member of the same size and sha256 at the same path (rooted
at `.tuning/` or bare), or, from 1024 bytes up, at any path (some archives hold renamed copies; 608 members of 13
bytes share one digest). Each archive's sidecar is checked as `sha256sum -c` reads it inside the folder. **An archive
holds files**: an empty directory or a symlink is not restored from it (s335's 22 empty `prepared/` directories;
the table lists each entry's).

**The status**, the first that applies (F2): `hold` (on `adocs/data/S358_hold.tsv`, read by a tracked script, or
linked into), `open`, `marker`, `not a run` (section 2 only), `no record`, `not archived`, `sidecar fails`,
`archived in part` (a regular file no archive holds that is not a binary, or a symlink or special file: a source or
build tree's files are left out of an archive and so make a unit `archived in part`), `archived whole` (every
regular file held, binaries apart, an executable or library by its first bytes). **The run** (F6): under `coord/`, the
coordinator's hand-back area, an entry is a run only if it is or holds a `.pgn` or a console fastchess wrote
(`Started game`, `Finished game` or `fastchess --- ` in its first 64 KiB); at the top level any `.pgn`, `.log`,
`.console` or `.out` makes one, unless the name starts `gate` or `mutation`.

**The modes**: the table; `--candidates`, the units that read `archived whole`, A1 every file held, A2 binaries
apart, with their archives' sha256, the check to run, and per unit the tracked files that name it and its restore
command (G6); `--verify <unit>...`, which reads every archive whole, keeps those whose sidecar passes, hashes every
file of each unit and reports `path`, `content`, `differing`, `changed` (newer than the archive), `missing`,
`binary`, `odd` and empty directories, exiting 1 on anything an archive does not hold (binaries allowed only with
`--allow-binaries`); `./<unit>`, `<unit>/` and `<unit>` are one unit (G8); `--manifest <entry>...`, what an archive
of an entry takes for `tar -T`. Both refuse, with exit 2, a path out of `.tuning/` and one that passes through a
symlink at all: its real path must be its own path under `.tuning/`'s real path. So a link leaving `.tuning/`
(`link/dir`, H1) is refused, and since round five one that stays in it (`B/sub`, `B` a link to `A`, whose removal
would delete part of `A`; I4) and a link to `.tuning/` itself, while a `.tuning/` reached through a link of its own
takes its units. No entry of today's `.tuning/` passes through a symlink. Every unit is refused or found before any
archive is read (H2).

**The restore** (G6): `tar -xJf "$ARCHIVE/NAME" -C .tuning <unit>` from the checkout's root for an archive whose
members are named from `.tuning/`'s top, as every S358 archive and every candidate's are; `tar -xJf "$ARCHIVE/NAME"
.tuning/<unit>` for the six older archives named from the checkout's root, and `./.tuning/<unit>` for one named
`./.tuning/...`, which the folder does not hold (H5). The script reads which from the member names, and a unit held
across several archives gets one command from each, by that archive's own form (H5, I4; no candidate is held so).
GNU tar takes a directory's name for every member under it: each of the thirteen candidates' commands names, in list
mode, exactly the unit's regular files (the three lanes' but their `engine.snapshot`), the `.tuning/` form
was listed on two older archives, and `sprt_s234_20260924_160533` was restored into the build folder and matched the
unit file by file in sha256 (the hand-back's `S358_v3_checks.txt`). An archive restores files only.

**The reading** (13:05, `adocs/data/S358_archive_table.txt` and `adocs/data/S358_removal_candidates.txt`, one reading,
I5 and I6): both started in the same second, 13:00:54, from a clone of the repository at `49af12c` with this commit's
tree staged, S406's file among it, against the main tree's `.tuning/`, each reading every archive whole (4 min 18 s at
a load of 7.0 to 9.1, the machine shared with other agents' work); before it every folder under `coord/` written today
held under 4 MB (`coord/S358` 3.8, `coord/S404` 0.4, `coord/S407` 0.5). The folder holds 135 archives, 1553.9 MB,
every sidecar passing. **Section 1**: 43 units, 43356.4 MB; `hold` 29 units, 40595.1 MB; `archived whole` 13, 1933.2
MB; `open` 1, `coord/S119_files`, 828.1 MB: S406, filed with this commit, names it, and an open step's record keeps a
unit off the list; without that it reads `archived in part` (its trees `src_A`, `src_AB`, `src_parent` are in no
archive). Of the 29 held, 15 (3351924736 bytes) are held only by a read or a link, which round one's table did not
see: `coord/S101`, `coord/S263_files`, `spsa_s261_20261013_123913`, `sprt_s136_20261028_003559` and
`sprt_s292_20261022_232728` by `S347_machine_hours.py`; `sprt_s097_v1_20260921_045106` and
`sprt_s236_v2_20260923_180311` by `S258_reread.py` (round three, G1); `s152_second_20261202_175610` and
`s375_ext_10_0.2_20261203_125817` by `S379_census.py`; `s152_gauntlet_20261202_133616` by `S152_gauntlet_reading.py`,
`S375_reading.sh` and `S379_census.py`; `s380` by `S380_causes.py` and `S380_stage.sh`; `s335` by `S335_findings.sh`
and `S336_records.sh`; `sprt_s124_20261112_060554` by `S124_adjudication.py` and `S124_partA_segments.py`;
`sprt_s296_20261027_000443` by the S121 and S296 mate-PV readers and S347; `s267_gauntlet_20261201_070037` by
`S267_gauntlet_reading.py` and `coord/S152`'s five links. **Section 2**: 2301 entries, 5381.3 MB; `archived whole`
213, 2042.1 MB; `hold` 134, 2454.6 MB (S258's other eight runs among them since round three); `not a run` 1890, 458.4
MB (hand-back folders of diffs, reviews, binaries and gate, suite, bench and mutation logs, and scratch: neither
archived nor listed); `no record` 51, 413.3 MB (runs no record names, 18 of them under `coord/`, the largest
`coord/S098`, 82.9 MB, and `coord/S240_rating.log` and `coord/S240r2_rating.log`, 58 to 59 MB: not archived, accept
(2) being the runs a record names); `open` 12, 12.0 MB; `archived in part` 1, `coord/S370` (a temporary source tree
under `evidence/tmp/`). None reads `not archived` or `sidecar fails`.

**What the one reading moved** against round four's two (the table at 10:23 read with the records of `49af12c`, the
candidates file at 11:21): `coord/S119_files` from `archived in part` to `open`, by S406; `s358_build` gone, removed in
round four; `coord/S407` new, 0.5 MB, `not a run`; `coord/S358` 1.5 to 3.8 MB and `coord/S404` 0.1 to
0.4 MB, both under the threshold, so `coord/S404`'s line among the units, 503439360 bytes at 11:21, is gone; and the
records: 70 entries' record counts move, and 22 units' record lists, three of them at an unchanged count: S406 names
13 units, `DEV_MANUAL.md` names `sprt_s234_20260924_160533`, `sprt_s236_v2_20260923_180311` and `coord/S263_files`,
`adocs/data/README.md` names `coord/S119_files`, and the views' exclusion drops `adocs/status.md` or
`adocs/decisions.md` from 11 held units. A1 and A2 are byte for byte as before;
one candidate's named-by line gains `DEV_MANUAL.md` (`sprt_s234_20260924_160533`, now 4 tracked files). On today's
tree at `49af12c`, the main checkout, the table and the candidates file read with and without the views' exclusion
differ in no status and no candidate (the candidates files are byte-identical); 62 entries' record lists shorten, 11
of them units, all held, and four entries under the threshold that read `not a run` either way are left with no
record (`coord/S341`, `coord/S373`, `coord/closeout`, `coord/gate_extra_perft_2026-12-01.log`).

**Round six keeps that reading byte for byte**, because nothing it reads changed. The reading reads the tracked
files' names, the commit messages, `.tuning/` and the archive folder, through the script's reading code. Every
top-level definition of the script but `self_test` is the same syntax tree as round five's (97 of 97 besides
`self_test`, compared with `ast`), so the code that read is the code this commit holds. Of the tracked files round six
changes, the script, its runner, their tables and this step file are excluded (`EXCLUDE`: no record, no reader), and
`DEV_MANUAL.md`, `adocs/data/README.md` and `tests/CMakeLists.txt` name exactly the entries they named in the reading's
clone (`names_in` over the 2344 entries, the same set before and after). S406's file is unchanged, and the commit
messages read are still `49af12c`'s.

### (2) The archives

**Round one**, 07:25:55 to 07:33:00: 15 built under `.tuning/s358_build/`, verified, moved, and one copied; 16
archives, 368245756 bytes.

| archive | bytes | members | holds | leaves out |
|---|---:|---:|---|---|
| `chesso_S097_v1_sprt_2026-09-21.tar.xz` | 26652084 | 2 | `sprt_s097_v1_20260921_045106/` | -- |
| `chesso_S236_v2_sprt_2026-09-23.tar.xz` | 54809852 | 2 | `sprt_s236_v2_20260923_180311/` | -- |
| `chesso_S238_sprt_2026-09-26.tar.xz` | 44311876 | 2 | `sprt_s238_20260926_145434/` | -- |
| `chesso_S231_spsa_lane_2026-09-19.tar.xz` | 33755304 | 6 | `spsa_s231_20260919_184156/`, its `.check.log` | `engine.snapshot`, the lane's engine binary |
| `chesso_S098_v1_spsa_lane_2026-09-15.tar.xz` | 33505584 | 6 | `spsa_s098v1_20260915_114938/`, its `.check.log` | `engine.snapshot` |
| `chesso_S222_spsa_lane_2026-09-14.tar.xz` | 33235520 | 5 | `spsa_s222_20260914_180558/` | `engine.snapshot` |
| `chesso_S210_f22_sprt_2026-09-13.tar.xz` | 36383008 | 4 | `sprt_s210_f22_20260913_205758/`, `sprt_s210_f22.log`, `sprt_s210_f22_aborted_tmp_outdir.log` | -- |
| `chesso_S210_debug_selfplay_2026-09-13.tar.xz` | 20066796 | 12 | `coord/s210_debug_selfplay{,40}.{log,out,pgn}`, `coord/s210b_debug_selfplay{,80}.{log,out,pgn}` | -- |
| `chesso_S369_sprt_2026-12-01.tar.xz` | 27827336 | 5 | `sprt_s369_20261201_232531/`, `s369_sprt.console`, `s369_sprt.load` | -- |
| `chesso_S234_sprt_2026-09-24.tar.xz` | 27353432 | 2 | `sprt_s234_20260924_160533/` | -- |
| `chesso_S335_smoke_2026-11-06.tar.xz` | 1737552 | 851 | `s335/`, its smoke runs and readings | -- |
| `chesso_S263_files_2026-10-13.tar.xz` | 25507944 | 429 | `coord/S263_files/`: logs, scripts, diffs, `runs/`, the two identical evaluation dumps | 15 binaries, 20496472 bytes: three libraries (`dump/{parent,cand}_libchesso_engine.a`, `dump/mut_lib.a`), three engines (`bin/{parent,cand}/chesso`, `bin/parent/chesso_copy`), three `bench_eval`, three `dump/eval_dump_*`, `bin/parent/perf_counters` and two objects (`bin/parent/evaluation_build.o`, `bin/cand/evaluation.cpp.o`); `xz --lzma2=preset=6,dict=128MiB`, so the second dump costs nothing |
| `chesso_S119_files_2026-10-12.tar.xz` | 622976 | 2667 | `coord/S119_files/` outside its trees: logs, diffs, `stage/`, `runs/` | trees `src_A`, `src_AB`, `src_parent` (677 MB, exports with their builds), 14 binaries (43.7 MB), 30 files other archives hold |
| `chesso_S101_coord_2026-11-01.tar.xz` | 2146812 | 1059 | `coord/S101/` outside its trees: Debug self-play logs, diffs, scripts, fits' logs | trees `base`, `costtree`, `guards_clone` (a clone at `f19b29f`, clean), `tree` (`git archive 4d3edf6` patched by the `patch_tree*.py` it holds), 837 MB; 40 binaries (83.5 MB); 61 files other archives hold |
| `chesso_S152_coord_rest_2026-12-03.tar.xz` | 10660 | 9 | the nine files of `coord/S152/` no archive held (record drafts, gate log, two probe checks) | -- |
| `chesso_S345_profile_run_2026-12-06.tar.xz` | 319020 | 26 | a byte copy of `coord/S345/S345_profile_run.tar.xz` (S345's raw callgrind outputs), sha256 `ae2d20c5...` as its own sidecar says; the source stays | -- |

Of these units, `coord/S263_files` and `coord/S101` now read `hold` (S347's read; `coord/S101` would read `archived in
part` without it), and so, since round three, do `sprt_s097_v1_20260921_045106` and `sprt_s236_v2_20260923_180311`
(S258's read); the three SPSA lanes are A2.

**Round two**, the finished runs under the threshold that a record names and no archive held (F6). One archive per
step (the step in the entry's name, else the step of its first record under `adocs/plan_*`), named
`chesso_S<nnn>_small_runs_<date>.tar.xz`, `small_runs_2` where the first name was taken; the date is the earliest
start stamp in the runs' names, else the earliest last write of the files taken. Same procedure as round one, by the
same `pack.sh` (in the hand-back's checks): `NO_COMPILE` and `df` before each, refusing under 40 GB free, no name
already in the folder, `nice -n 19 xz -T6`, `xz -t`, `sha256sum -c` in the build directory, the member list equal to
the manifest in order, the largest member extracted and compared by sha256, `mv` of the archive and then the
sidecar, `sha256sum -c` inside the folder.

- First set, by the fastchess-only run rule then in force: estimate stated first, 1689615912 raw bytes at round
  one's measured 5.25 MB/s, five to six minutes; it took 08:43:30 to 08:51:02, 7 min 32 s (3.7 MB/s; load 4.5 to
  8.7, another agent's tests running). 53 archives, 266587592 bytes.
- Second set, after the run rule was widened at the top level (screens, costs, fits, generations, SPSA results):
  estimate under a minute for 6215266 raw bytes; 09:02:21 to 09:02:26. 12 archives, 745896 bytes.
- `df` before the first set 70014767104 bytes available, after the second 69745164288 (of 481576673280).

| archive | bytes | members | raw bytes taken | entries |
|---|---:|---:|---:|---|
| `chesso_S020_small_runs_2026-10-04.tar.xz` | 976228 | 71 | 17160883 | `coord/S020_files` |
| `chesso_S022_small_runs_2026-09-29.tar.xz` | 1988732 | 8 | 35230869 | `coord/S022_v2_debug_selfplay`, `coord/S022rm_S244_debug_selfplay` |
| `chesso_S024_small_runs_2026-09-12.tar.xz` | 11678460 | 3 | 51360334 | `s024v1_sprt.log`, `s024v1_sprt_20260912_080633` |
| `chesso_S033_small_runs_2026-08-16.tar.xz` | 1364 | 1 | 13467 | `sprt_s033_unbounded_aborted.log` |
| `chesso_S039_small_runs_2026-10-14.tar.xz` | 1699008 | 319 | 26178084 | `coord/S039` |
| `chesso_S042_small_runs_2026-09-12.tar.xz` | 7617664 | 6 | 33905155 | `s042_nonreg.log`, `s042_nonreg_20260912_035128_ABORTED_busy_core`, `s042_nonreg_20260912_035728` |
| `chesso_S065_small_runs_2026-08-16.tar.xz` | 24568 | 1 | 531285 | `sprt_s065_fit.log` |
| `chesso_S085_small_runs_2026-08-21.tar.xz` | 22480 | 1 | 464413 | `sprt_S085.log` |
| `chesso_S091_small_runs_2026-09-14.tar.xz` | 2976548 | 6 | 28248293 | `coord/S091_debug_selfplay.log`, `coord/S091_debug_selfplay.out`, `coord/S091_debug_selfplay.pgn` and 2 more |
| `chesso_S093_small_runs_2026-08-22.tar.xz` | 254444 | 2 | 5717474 | `sprt_s093_v1.log`, `sprt_s093_v2.log` |
| `chesso_S095_small_runs_2026-09-20.tar.xz` | 19619696 | 7 | 95717815 | `coord/s095_debug_selfplay`, `sprt_s095.log`, `sprt_s095_20260920_185845` |
| `chesso_S097_small_runs_2026-09-21.tar.xz` | 16131720 | 12 | 96160109 | `coord/s097_v1_debug_selfplay`, `coord/s097_v2_debug_selfplay`, `sprt_s097_v1.log` and 2 more |
| `chesso_S098_small_runs_2026-09-15.tar.xz` | 60850012 | 16 | 275561059 | `coord/S098v3_removal`, `sprt_s098_v1_20260915_211910`, `sprt_s098_v1_leg2_20260916_030934` and 6 more |
| `chesso_S108_small_runs_2026-08-23.tar.xz` | 136532 | 1 | 2694682 | `sprt_s108.log` |
| `chesso_S109_small_runs_2026-09-13.tar.xz` | 4723264 | 7 | 19626608 | `s109_ltc.log`, `s109_ltc_20260913_100109`, `sprt_s109.log` and 2 more |
| `chesso_S114_small_runs_2026-09-30.tar.xz` | 2926480 | 12 | 50476447 | `coord/S114_debug_selfplay`, `coord/S114_v2_debug_selfplay`, `coord/S114rm_debug_selfplay` |
| `chesso_S115_small_runs_2026-09-30.tar.xz` | 658188 | 4 | 10899043 | `coord/S115_debug_selfplay` |
| `chesso_S117_small_runs_2026-10-05.tar.xz` | 1038640 | 56 | 18135307 | `coord/S117_files` |
| `chesso_S120_small_runs_2026-10-05.tar.xz` | 1186592 | 194 | 15395307 | `coord/S120_files` |
| `chesso_S121_small_runs_2026-10-27.tar.xz` | 7654872 | 44 | 28842414 | `coord/S121` |
| `chesso_S123_small_runs_2026-10-30.tar.xz` | 3012144 | 43 | 19293986 | `coord/S123` |
| `chesso_S125_small_runs_2026-10-30.tar.xz` | 2536660 | 45 | 41909884 | `coord/S125` |
| `chesso_S130_small_runs_2026-08-22.tar.xz` | 3244 | 1 | 54677 | `sprt_s130.log` |
| `chesso_S132_small_runs_2026-09-21.tar.xz` | 11202372 | 10 | 62677800 | `coord/s132_debug_selfplay`, `sprt_s132.log`, `sprt_s132_20260921_172443` and 2 more |
| `chesso_S148_small_runs_2026-09-08.tar.xz` | 167348 | 4 | 3431247 | `s148_debug.log`, `s148_debug.out`, `s148_debug.pgn` and 1 more |
| `chesso_S151_small_runs_2026-09-12.tar.xz` | 2813208 | 3 | 11762452 | `s151_ltc_20260912_233659`, `sprt_s151.log` |
| `chesso_S165_small_runs_2026-08-23.tar.xz` | 194280 | 1 | 3876223 | `sprt_s165.log` |
| `chesso_S171_small_runs_2026-09-07.tar.xz` | 139160 | 2 | 4601805 | `s171_debug_selfplay.log`, `sprt_s171_matepv.log` |
| `chesso_S188_small_runs_2026-09-22.tar.xz` | 5513284 | 7 | 31025661 | `coord/s188_debug_selfplay`, `sprt_s188.log`, `sprt_s188_20260922_110704` |
| `chesso_S190_small_runs_2026-09-16.tar.xz` | 1109780 | 3 | 20202199 | `coord/debug_selfplay.log`, `coord/debug_selfplay.out`, `coord/debug_selfplay.pgn` |
| `chesso_S198_small_runs_2026-09-08.tar.xz` | 7964 | 1 | 152868 | `aa_s198.log` |
| `chesso_S199_small_runs_2026-09-13.tar.xz` | 2539800 | 7 | 11178753 | `coord/S199_selftest`, `s199_drift.log`, `s199_drift_20260913_090435` |
| `chesso_S207_small_runs_2026-09-11.tar.xz` | 90960 | 1 | 1895236 | `sprt_s207.log` |
| `chesso_S212_small_runs_2026-09-13.tar.xz` | 1262392 | 3 | 5667570 | `aa_s212.log`, `s212_aa_20260913_041730` |
| `chesso_S219_small_runs_2026-09-12.tar.xz` | 1286980 | 2 | 5879599 | `s219_aa_20260912_005458` |
| `chesso_S222_small_runs_2026-09-15.tar.xz` | 8160980 | 3 | 36025509 | `sprt_s222.log`, `sprt_s222_20260915_040001` |
| `chesso_S223_small_runs_2026-09-13.tar.xz` | 809256 | 7 | 13088288 | `coord/S223` |
| `chesso_S231_small_runs_2026-09-20.tar.xz` | 16611504 | 7 | 81541759 | `coord/s231_p3_debug_selfplay`, `sprt_s231.log`, `sprt_s231_20260920_044538` |
| `chesso_S234_small_runs_2026-09-24.tar.xz` | 1034320 | 5 | 18524536 | `coord/s234_debug_selfplay`, `sprt_s234.log` |
| `chesso_S235_small_runs_2026-09-25.tar.xz` | 17552604 | 7 | 90140500 | `coord/s235_debug_selfplay`, `sprt_s235.log`, `sprt_s235_20260925_033903` |
| `chesso_S236_small_runs_2026-09-23.tar.xz` | 24553808 | 16 | 146371999 | `coord/s236_debug_selfplay`, `coord/s236_removal_debug_selfplay`, `coord/s236_v2_debug_selfplay` and 3 more |
| `chesso_S237_small_runs_2026-09-25.tar.xz` | 11570796 | 5 | 55898313 | `coord/S237_selfplay`, `sprt_s237_20260925_221105` |
| `chesso_S238_small_runs_2026-09-26.tar.xz` | 810924 | 3 | 13968024 | `coord/S238_selfplay` |
| `chesso_S253_small_runs_2026-10-05.tar.xz` | 820680 | 181 | 13978677 | `coord/S253_files` |
| `chesso_S261_small_runs_2026-10-13.tar.xz` | 103700 | 120 | 886381 | `coord/S261` |
| `chesso_S279_small_runs_2026-10-13.tar.xz` | 1441264 | 50 | 24500436 | `coord/S279` |
| `chesso_S286_small_runs_2026-10-15.tar.xz` | 1836316 | 288 | 30391965 | `coord/S286` |
| `chesso_S289_small_runs_2026-10-22.tar.xz` | 1008108 | 31 | 15964224 | `coord/S289` |
| `chesso_S292_small_runs_2026-10-22.tar.xz` | 2353708 | 144 | 28171537 | `coord/S292` |
| `chesso_S293_small_runs_2026-10-23.tar.xz` | 1023872 | 20 | 16427376 | `coord/S293` |
| `chesso_S296_small_runs_2026-10-26.tar.xz` | 1732480 | 168 | 45298213 | `s296` |
| `chesso_S369_small_runs_2026-12-01.tar.xz` | 1083716 | 34 | 22342057 | `coord/S369` |
| `chesso_S370_small_runs_2026-12-03.tar.xz` | 34488 | 14 | 167110 | `coord/S370` |
| `chesso_S055_small_runs_2026-10-05.tar.xz` | 388920 | 53 | 1689192 | `S055` |
| `chesso_S065_small_runs_2026-08-14.tar.xz` | 632 | 1 | 2931 | `tuner_v2.log` |
| `chesso_S085_small_runs_2_2026-08-21.tar.xz` | 340 | 1 | 285 | `spsa_S085.log` |
| `chesso_S098_small_runs_2_2026-09-15.tar.xz` | 688 | 1 | 999 | `spsa_s098v1.log` |
| `chesso_S100_small_runs_2026-08-14.tar.xz` | 972 | 2 | 7569 | `tuner_v2_frozen.log`, `tuner_v2_killed.log` |
| `chesso_S122_small_runs_2026-11-04.tar.xz` | 6460 | 4 | 53248 | `s122_generate.console`, `s122_sample.console`, `s122_screen_all.console` and 1 more |
| `chesso_S135_small_runs_2026-10-25.tar.xz` | 22740 | 11 | 122180 | `s135_apply_diag`, `s135_cost.console`, `s135_cost2.console` and 1 more |
| `chesso_S222_small_runs_2_2026-09-15.tar.xz` | 772 | 1 | 1745 | `spsa_s222.log` |
| `chesso_S231_small_runs_2_2026-09-20.tar.xz` | 696 | 1 | 1226 | `spsa_s231.log` |
| `chesso_S254_small_runs_2026-10-05.tar.xz` | 10072 | 20 | 121757 | `S254` |
| `chesso_S294_small_runs_2026-10-26.tar.xz` | 255808 | 177 | 3879313 | `s294` |
| `chesso_S337_small_runs_2026-11-06.tar.xz` | 57796 | 25 | 334821 | `s337` |

Left out by the manifest and so still only on the disk: binaries, 100642404 bytes in the first set (S120's, S253's,
S286's, S292's, S296's and S369's builds) and 10746680 in the second (S055's, S135's and S294's), and `coord/S370`'s
temporary source tree, 86 files. 65 archives, 267333488 bytes, added in round two; 81 in the step. Every sha256 is in
the table's archive section. Of the 70 archives in the folder before round two (the table at 08:40 lists each with its
sha256), every one has the same sha256 and a passing sidecar after it; nothing in the folder was replaced or
rewritten; no conflict copy appeared; `sha256sum -c` over all 136 sidecars inside the folder passes (135 archives and
the corpus README's).

### (3) Nothing deleted; the question, whole

No run, corpus, archive or file outside `.tuning/s358_build/` was deleted, moved or rewritten; that folder was
removed after its archives were moved and checked inside, the one removal of each round (rounds three to five built
no archive; round three's folder held the cache, the scratch measurements and one unit restored to try the command,
and rounds four and five wrote nothing under `.tuning/` but their hand-backs). The list is
`adocs/data/S358_removal_candidates.txt`; `--verify` passed on every unit of it at 10:24 to 10:28 (below), and again
with round five's script and the reading's cache at 13:06:15 to 13:06:32.

**The question for the owner: what may leave the working disk now?** (DEC-265's form; the list is
`adocs/data/S358_removal_candidates.txt`, read 2026-12-06 13:05 with the table it draws on, one reading of this
commit's tree.)

*Why it is asked.* DEC-386 (6) and DEC-372 (4): nothing leaves the working disk before its archive is verified and
the owner has ruled on a list. The disk had 68463259648 bytes free of 481576673280 at 13:00, as the reading began.
S358 has archived and verified; a removal is a one-way door, and the one fact it rests on is not in the repository or
on this machine: whether the archives also exist somewhere else.

*The risk, read before the options.* **The only verified copy of each archive is on the same filesystem as the run it
holds, and nobody has checked that Synckeeper carried the new archives to another machine.** The archive folder and
`.tuning/` are both on `/dev/mapper/data-root`. Five of the eight archives behind A1 and all three behind A2 were
written today by S358.

*What is not on any list.* The 29 units held: the corpora and pools (DEC-372 (4): `s122`, `s082`, `s083`,
`selfplay_v2.tsv`, `selfplay_v2_dedup.tsv`, and the screens' samples in `s121`, `s123`, `s125`, `s135`, `s136`), the
open steps' folders (S126's `s126` and `coord/S126`; at 13:05 no other folder held anything over the threshold),
`coord/S124`'s guard rows, `coord/S152`'s anchor engines (DEC-392 (6)), and 15 units, 3351924736 bytes, that a tracked
script reads or a symlink points into (the step file names each and its reader; `S258_reread.py`'s two,
`sprt_s097_v1_20260921_045106` and `sprt_s236_v2_20260923_180311`, were on round two's list). `coord/S119_files`,
828.1 MB, reads `open`: S406, filed with this commit, names it; its source trees are in no archive, so it would read
`archived in part` and be no candidate either. Every entry under 100 MB (2301, 5381.3 MB): never a candidate.

**(1) Remove A1: 10 units, 1419927552 bytes freed, every regular file held by one of 8 archives.**

| unit | bytes | archive |
|---|---:|---|
| `sprt_s238_20260926_145434` | 189169664 | `chesso_S238_sprt_2026-09-26.tar.xz` (S358) |
| `sprt_s210_f22_20260913_205758` | 158867456 | `chesso_S210_f22_sprt_2026-09-13.tar.xz` (S358) |
| `coord/s210_debug_selfplay40.log` | 157741056 | `chesso_S210_debug_selfplay_2026-09-13.tar.xz` (S358) |
| `s375_ext_30_0.6_20261203_204017` | 156594176 | `chesso_S375_extension_2026-12-04.tar.xz` |
| `coord/s210b_debug_selfplay80.log` | 147345408 | `chesso_S210_debug_selfplay_2026-09-13.tar.xz` (S358) |
| `rating_S240r2_20260927_093311` | 133726208 | `chesso_S240_rating_runs_2026-09-27.tar.xz` |
| `rating_S240_20260927_062718` | 129507328 | `chesso_S240_rating_runs_2026-09-27.tar.xz` |
| `sprt_s369_20261201_232531` | 122114048 | `chesso_S369_sprt_2026-12-01.tar.xz` (S358) |
| `sprt_s234_20260924_160533` | 116785152 | `chesso_S234_sprt_2026-09-24.tar.xz` (S358) |
| `s267_gauntlet_20261201_025232` | 108077056 | `chesso_S267_reading_2026-12-01.tar.xz` |

Each archive's sha256 is in the candidates file, with each unit's restore command. *Changes*: 1.42 GB more free.
*Costs*: reading one of these runs again means restoring it first, one `tar -xJf` per unit. *Risks*: **the only
verified copy of each of these archives is on the same filesystem as the run it holds, and nobody has checked that
Synckeeper carried the new archives to another machine**; a disk loss after the removal loses the run.
`coord/S267/RUNNING.md`, a stale marker of the finished S267, names `s267_gauntlet_*` as running state; it stays and
points at a removed folder. *Leaves unmeasured*: whether a script outside the search (untracked, in another language)
reads one of these paths; and every reading that is given its run as an argument, which no search of the tree can
find. Once a unit is removed, a re-run of any reading over it needs the unit restored from its archive first. The
candidates file lists, per unit, the tracked files that name its path, which is where those readings show:
`s375_ext_30_0.6_20261203_204017` is `S380_causes.py --run pooled30`'s input, recorded by sha256 in `S380_zero.txt`
and `S380_o.txt`; the pair readings of `sprt_s238_20260926_145434`, `sprt_s234_20260924_160533` and
`sprt_s210_f22_20260913_205758` name them in their `*_sprt_pairs.txt` (`S238_sprt_pairs.txt`,
`S234_sprt_pairs.txt`, `S210_f22_sprt_pairs.txt`), `S267_bins.py`'s of `sprt_s369_20261201_232531` in
`S369_bins.txt`, and `S267_forfeit_signatures.py`'s of `s267_gauntlet_20261201_025232` in
`S267_gauntlet_forfeit_signatures.txt`.

**(2) Remove A1 and A2: 13 units, 1933152256 bytes freed.** A2 adds three SPSA lanes, 513224704 bytes, each held by
its own archive (all three written by S358) but for its `engine.snapshot`, the engine binary the lane ran, which no
archive holds (9321104 bytes in all):

| unit | bytes | archive | not held |
|---|---:|---|---|
| `spsa_s231_20260919_184156` | 172498944 | `chesso_S231_spsa_lane_2026-09-19.tar.xz` | `engine.snapshot` 3110088 |
| `spsa_s098v1_20260915_114938` | 170663936 | `chesso_S098_v1_spsa_lane_2026-09-15.tar.xz` | `engine.snapshot` 3105520 |
| `spsa_s222_20260914_180558` | 170061824 | `chesso_S222_spsa_lane_2026-09-14.tar.xz` | `engine.snapshot` 3105496 |

*Changes*: 1.93 GB more free. *Costs*: as (1), and the three snapshots are gone; a lane is then replayed only by
rebuilding its engine from the commit the lane's log names. *Risks*: as (1): **the only verified copy of each of these
archives is on the same filesystem as the run it holds, and nobody has checked that Synckeeper carried the new
archives to another machine**; and a rebuild may not reproduce the snapshot byte for byte. *Leaves unmeasured*: as
(1), the restore first included, and whether a rebuilt engine plays as the snapshot did.

**(3) Remove nothing now.** *Changes*: nothing; 68.5 GB stays free. *Costs*: the 1.93 GB stay on the disk.
*Risks*: none new; the runs and their archives stay two copies on one disk. *Leaves unmeasured*: nothing.

*Either removing option, just before the removal*: `--verify` on exactly the units to be removed, without `--cache`
(the commands are in the candidates file; A2 with `--allow-binaries`). It passed today on all 13 (A1 at 10:24:57 to
10:26:57, `VERIFY-OK 10 of 10 units`, every file at its own path; A2 at 10:26:57 to 10:28:57 with
`--allow-binaries`, `VERIFY-OK 3 of 3 units`; both again at 13:06 with round five's script, from its cache); a pass
today does not cover a later day.

*Recommendation*: **(3) now; (1) once you have confirmed on your other machine that the eight archives behind A1 are
there with the sha256 the candidates file lists, and `--verify` has passed on the ten units just before the
removal.** Then every file removed is held byte for byte in a second place. A2 only if the three engine snapshots
are not wanted; S358 cannot tell whether they are.

### (4) The manual

`DEV_MANUAL.md` gains "Archive a finished run, and what may then leave the disk": the entry, the unit, the records,
the reads (the two ties, a test's literals) and what their search cannot see, the links, the statuses, the timings
with the archive count each was taken at, the procedure for one archive per run set, the dating rule,
`--candidates`, the restore command in its two forms (round four adds the `./.tuning/` form and one command per
archive for a unit held across several, round five that each is by its archive's own form) and that an archive
restores files only, `--verify` as the check just before a removal with its refusals (round four: by the real path,
before any archive is read; round five: any path through a symlink), the mutant run after an edit (round six: the
uncut test first, each cut in a decoy repository), what the self-test's write guard and git guard hold (round five
corrects round four's sentence, which claimed more; round six adds where git runs and names what is not held, a
double cut among it), and the owner's ruling; and its layout row for
`.tuning/`, which is gitignored but for the `.py` files `.gitignore` keeps (`!.tuning/*.py`, four tracked). Each
statement traced to the script or to `.moltke.local.md`'s archive section. `MANUAL.md` checked: it speaks of the
engine's UCI surface and nothing of `.tuning/`; no change. No `src/` change.

### (5) The test

`test_s358_archive_table` (fast, both builds): 144 checks on a fabricated `.tuning/`, archive folder and repository,
`main()` and `render()` driven on planted folders in temporary directories only. The cases the fast checks required
are there: hold over an archived unit, a file changed in place at its path and size (the table reads it unheld,
`--verify` reads it `changed`), the short-name near miss, the threshold edge, the `coord/` split, a failing and a
missing sidecar; and round three's (G1, G2, G5, G7, G8): a read through a data file a fixed list names, joined by an
f-string, by `+` and by a `%s` template, against seven near misses (a name the list does not make, the made name in
another directory, a whole literal, a literal outside a list, a list holding a name, a literal not in a suffix's
place, the same join in shell); an f-string path; a test's joined path against the same code in a tool and a test's
whole literal; `--verify` on a unit whose one fault is a `changed` file and on a short file whose bytes an archive
holds only at another path; `--verify ./unit`, `unit/` and `unit` giving one answer and four paths out of `.tuning/`
refused; the archive roots and restore commands; the candidates file's named-by and restore lines; and git reading
the repository's own configuration alone, with a global configuration planted in the test's home and a
`GIT_CONFIG_COUNT` variable planted as if inherited. Round four's, in a third planted tree (H1, H2, H5, H6): a unit
reached through a symlink out of `.tuning/`, whose file an archive holds by content so that round three's `--verify`
passed it, refused with exit 2 by `--verify` and `--manifest`, as are the link itself, `../tuning/<unit>` and a real
unit's absolute path; `index_archive` watched, seen called once for a unit that is taken and never for a refused or
a missing one; a unit spelt `<unit>/x/..` answered as `<unit>`; a candidate held across two archives printing a
restore from each, and one in an archive named from `./.tuning/` printing `./.tuning/<unit>`; four near misses of the
fixed-list join, each the reviewer's plant (a nested display, which spoils the list it sits in; a `tools/` script
opening a name it makes in `adocs/data/`; a literal starting `{}`; f-string text before its field, which is no
suffix); the candidates output ending in one newline; and the write guard below, refusing a path outside its
directory as written or through a link. Round five's (I1, I2, I4, I5): git taking the repository it is pointed at, its
own index and work tree, with an inherited `GIT_DIR`, `GIT_INDEX_FILE` and `GIT_WORK_TREE` planted; the trap those
name left byte for byte as written; the git guard stopping git for `GIT_DIR`, `GIT_INDEX_FILE`, `GIT_WORK_TREE`,
`GIT_CONFIG_PARAMETERS` and `LANG` each, and letting it run in the planted environment alone; a hard link from outside
refused; a path through a link to a unit, a link to `.tuning/` itself and a path through it refused by `--verify` and
`--manifest` before any archive is read; a `.tuning/` reached through a link of its own taking its units; a unit
across a top-rooted and a `./.tuning/`-rooted archive printing each restore by its own archive's form; and the plan's
three shared views read as no record, with `adocs/plan_done/plan.md` and `adocs/data/status.md` still read. Round
six's (J1, J4): the test's working directory its temporary directory; from inside the test's own repository, a git
call naming none finding none; the guard stopping git for a ceiling other than the temporary directory's parent
(empty, or `/`) and for a PATH other than the caller's; git refusing a path argument outside the temporary
directory in each form (absolute and not yet made, after `--git-dir=`, climbing, through the test's link `up`) and
running on one inside, absolute or relative; and `adocs/status.md.orig` still read as a record.

**The write guard** (H3, I2): every path the test's own helpers write -- a file, a directory, a symlink's name, a hard
link's name and its source, a time stamp, an archive, and the repositories and cache it hands git and the script --
goes through one check that it lies under the test's temporary directory as written and with every link resolved, or
the test stops before writing. The planted `.gitconfig` is written to the temporary home by its own path, never
through `$HOME`. The test's helpers do not check git's writes path by path; three rules hold where git runs and what
it may name, and the environment holds what it reads. **Where git runs** (J1): the test's working directory is its
temporary directory from before its first write to after its last, so every program it starts, git among them, and
every relative path start there, not in the caller's directory; the test's own git calls run in the temporary
directory whatever the process's working directory, and refuse, before git starts, an argument naming a path outside
it in four forms (absolute, after `--option=`, climbing with `..`, or an existing name such as a link); a new name
under an existing link, such as `up/x` under the test's link `up`, is not resolved and gets through: only an added
call can make one, no cut can, and it reaches TMPDIR's top, where `up` points (the sixth fast check's note 1);
`GIT_CEILING_DIRECTORIES` at the temporary directory's parent stops git's search for a repository at the temporary
directory, for the test's calls and the script's. **The git environment** (G7, H3, I1): every git process of the test,
its own calls and the script's, runs in an environment built from nothing: the caller's PATH, HOME and XDG_CONFIG_HOME
in the temporary directory, GIT_CONFIG_GLOBAL and GIT_CONFIG_SYSTEM at `/dev/null`, GIT_CONFIG_NOSYSTEM and
GIT_ATTR_NOSYSTEM set, the ceiling, and an author and committer; no variable of the caller's passes. A guard checks
that environment where it is set up, before the script's first git call, and again in each of the test's own: any
other variable set, a home outside the temporary directory, a configuration switch not set, a ceiling other than the
temporary directory's parent or a PATH other than the caller's stops the test before git runs. The test first plants,
as if inherited, `GIT_DIR`, `GIT_INDEX_FILE` and `GIT_WORK_TREE` into a trap, a repository it writes by hand in its
temporary directory, with `GIT_CONFIG_COUNT`, a key and a value, and `GIT_CONFIG_PARAMETERS`, and checks that none
reaches git (above). So T21 and K07, the fourth fast check's, and F3, the fifth's, stop before any git process starts;
D1 to D3 stop at git's first failure to find a repository, with nothing written. **The runner** runs the uncut test
and every cut inside a decoy repository of its own (a commit, a staged and an unstaged change), its working directory
and TMPDIR inside the decoy, with a home and an inherited `GIT_DIR`, index and work tree of its own; it counts the git
processes each test starts by a `git` first on PATH and stops unless the uncut test, passing, is seen to start git
through it; and a cut that moves the decoy's HEAD, index, status or `.git`, the home or the trap is reported as moved.
On round five's code the same runner reports D1, D2 and D3 as moving the decoy (the index, then a commit, then
everything staged and committed) and F3 as surviving with "git 0"; on this code nothing moves and F3 dies on the
guard. Every such run was made in a scratch folder under the worktree's `.tuning/`, in a private user and mount
namespace with the main checkout mounted read-only and its `.git`, every worktree's git directory with it, under an
empty tmpfs. **What none of this holds:** two cuts together, such as the environment's clearing with the guard, after
which git takes a caller's `GIT_OBJECT_DIRECTORY` or `GIT_TEMPLATE_DIR` and writes objects or runs hooks there (the
fifth fast check's note 3), or the ceiling with a call's `-C`; a write that does not go through the test's helpers,
as any edit of a test may make; and three additions `git()` lets through unrefused (the sixth fast check's notes 1 and
3): a new name under an existing link (above), a path inside a `-c name=value` value (`core.worktree=../x`), and an
`env=` keyword passed to `git()`, which replaces the planted environment. Nor does the runner's decoy watch TMPDIR's
top: a cut's TMPDIR is the decoy's ignored `tmp/`, so a write there outside the test's temporary directory is
reported as moving nothing, as the sixth fast check's added call showed. Before round four an edit that dropped the
planted HOME would have overwritten the user's `~/.gitconfig` (round four showed it on round three's code with HOME at a
scratch folder). Strace over the whole self-test in the masked namespace, every write-like call of the test and of the
25 processes under it resolved against its process's working directory: none outside TMPDIR, and the test passes no path
relative to its working directory to any file call; it starts only git (and git its own `git-core` helper), never tar,
xz, sha256sum, du or find, whose work the script does in Python. Round five's strace, HOME at a scratch folder: the 22
git processes touch no configuration, ignore or attributes file outside the temporary directory; round two's version
opened `~/.gitconfig` 20 times and `~/.config/git/ignore` once and probed `/etc/gitconfig` 20 times.

**The cuts**, `adocs/data/S358_script_mutants.py`, its table `adocs/data/S358_script_mutants.txt` (G4): 166
single-site cuts, each run against the self-test in a temporary copy: S358's own 34 of round one, the first fast
check's 25 less R22 and R23, which are M11 and M23, 39 of round two's code, the second fast check's three survivors
under its ids (F09, F11, F15, G2), 21 of round three's code, the third fast check's eight under its ids (C01 to C08,
H5), 11 of round four's code (U01 to U11), the fourth fast check's four under its ids, re-anchored to round five's
code (K07, V01, V02, V04), 5 of round five's code (W01 to W05), the fifth fast check's five under its ids (D1 to D3,
F2, F3), and 13 of round six's code (X01 to X13); T21, U01, U08 and R20 re-anchored where round five moved their code,
U01 and W03 where round six did. All 166 die. F09, F11 and F15 are killed by the three cases added for them, red on
the reviewer's own cuts; F11 was an equivalent mutant on round two's code, which checked the 1024-byte floor again
where `--verify` looks a file up, so round three keeps the one check where the index is built (no behaviour moves).
C01 to C06 survived round three and die on the four join cases and the two restore cases round four added for them;
C01 and C04 read more than the rule, the safe direction, and were cheap to kill. C08 died on round three's code by the
lexical refusal and would have survived round four's real-path refusal, which refuses `a/../..` without it; the
`<unit>/x/..` case kills it. U01 to U05 drop one setting each from the planted environment and die on the git guard,
where round three left them uncut as redundant layers. Each new case was observed red under the cut that removes its
rule (T01 to T21, C01 to C06, U06 to U11, V01 to W05, F2, X01 to X06, X08 to X10), which is its red-first evidence;
U08, U10 and U11 put back round three's behaviour on H1, H2 and H6, and W01 round four's on I4, so the cases that kill
them are red on the earlier code. T21, K07, F3 and X07 die on the guard itself, before any git process; D1 to D3 and
X11 to X13 die where git, run in the temporary directory, finds no repository. The fourth fast check's other survivors
are equivalent on this code: K09 (the dirname form, which `realpath` subsumes), K11 (the temporary root unresolved,
killed only under a symlinked TMPDIR), K12 (no author name: git takes the passwd name) and V05 (`if` for `while`);
none is in the runner, and the docstring says why for V05.

### Deviations, stated

- Accept (2) is read as the brief's goal reads it, every run a record names, whatever its size; round one's
  narrowing to units is withdrawn. A run no record names is out of it (51 entries, 413.3 MB).
- Round one's choice that a console `adocs/data/` carries byte for byte is not archived again is withdrawn: round two
  archived every run console a record names, carried or not, and round three took the sentence out of
  `DEV_MANUAL.md` (G3).

### Choices of this step (the coordinator may overturn any)

- A source or build tree is not an exclusion class: its files are left out of an archive, so its unit reads
  `archived in part` and is no candidate. Binaries are one (A2).
- A `.log` or `.out` beside a script with its stem is that script's console, not a read.
- A script is tied to a data file by two name forms only, its stem and a fixed-list join (Python); a whole literal
  and two literals that only concatenate tie nothing. The join does not check that the script opens the path the
  file records; on this tree it matches `S258_reread.py` alone, which does.
- In a test under `tests/`, only a literal alone names an entry: a test builds its paths under a planted root.
- The run rule: under `coord/` a PGN or a fastchess console only; at the top level any PGN or log, `gate*` and
  `mutation*` apart.
- Small runs grouped one archive per step; the step from the first plan record when the name has none.
- Archives are dated by the run's start stamp, else by the last write.
- `coord/S152/anchors` is read as the anchor engines the owner keeps (DEC-392 (6)), so `coord/S152` is held.
- The table and the candidates file are one reading of this commit's tree (round five, I5, I6): a clone at
  `49af12c` with the tree staged, S406's file among it, so `coord/S119_files` reads as an open step's record makes it
  read; the `repo` line names the clone. A reading taken later at the commit itself would also see the commit's own
  message, which the draft keeps free of any entry's name.
- `adocs/plan.md`, `adocs/status.md` and `adocs/decisions.md` are no record (round five, the coordinator's ask): they
  are rewritten at every close with lists copied from step files, which hold what they copy.
- The self-test's git refuses a path argument in four forms (absolute, after `--option=`, climbing, an existing
  name) and only those: a relative name not yet made is not resolved, so a new name under an existing link, such as
  `up/x` under the test's link `up`, gets through and reaches TMPDIR's top, where `up` points. Only an added call can
  make one, no cut can, so round seven words it rather than resolving every argument, which would remove the
  pre-filter X03, X05 and X06 cut and move the runner's table (the sixth fast check's note 1). Its PATH must be the
  caller's, so a test that needs another PATH for git fails rather than finds one (round six).
- The runner's decoy wraps each cut's working directory and TMPDIR, not the caller's: started inside a checkout, it
  still puts the decoy between a cut's git and that checkout, nearer than the checkout's own `.git` (round six).
- The threshold is decimal bytes on du's allocated blocks, `coord/` split one level; `--min-bytes` and `--split`
  move it. The script sits in `adocs/data/` beside its outputs, its mutant runner and kill table beside it, as
  S400's are.
