id:         S406
goal:       the units S358 left held or unnamed are settled, in three parts: (a) the trees in `coord/S119_files` and `coord/S101` shown rebuildable from a commit the repository holds, or their sources archived, and S347's read settled; (b) for each of the 15 units S358 found held only by a read or a link, every reading script and the five `coord/S152` links ruled final or kept; (c) the 51 runs under 100 MB that no record names, each named and archived or classed scratch
accepts:    (a) each tree -- `src_A`, `src_AB` and `src_parent` in `coord/S119_files` (677 MB with their builds), `base`, `costtree`, `guards_clone` and `tree` in `coord/S101` (837 MB) -- either rebuilt from a commit the repository holds, by the patch or script that made it where there is one (`tree` is `git archive 4d3edf6` patched by the `patch_tree*.py` beside it), and compared file by file by sha256 with the tree on disk, build outputs apart, the commit and the comparison recorded under `adocs/data/`; or, where no commit rebuilds it (`guards_clone`'s `HEAD`, `f19b29f`, is a scratch commit S358 found in no other repository), its sources archived by S358's procedure; and `S347_machine_hours.py`'s read of `coord/S101` settled by (b)'s ruling on that script; the binaries no archive holds in the two units (142 files, 122377784 bytes, and 113 files, 123773006 bytes, as S358's table reads them, the trees' builds among them) stay an exclusion class, so either unit is at most a candidate under `--allow-binaries`, as A2's lanes are; (b) for each script that reads one of the 15 units -- `S347_machine_hours.py` (`coord/S101`, `coord/S263_files`, `spsa_s261_20261013_123913`, `sprt_s136_20261028_003559`, `sprt_s292_20261022_232728`, `sprt_s296_20261027_000443`), `S258_reread.py` (`sprt_s097_v1_20260921_045106`, `sprt_s236_v2_20260923_180311`), `S379_census.py` (`s152_second_20261202_175610`, `s375_ext_10_0.2_20261203_125817`, `s152_gauntlet_20261202_133616`), `S152_gauntlet_reading.py` and `S375_reading.sh` (`s152_gauntlet_20261202_133616`), `S380_causes.py` and `S380_stage.sh` (`s380`), `S335_findings.sh` and `S336_records.sh` (`s335`), `S124_adjudication.py` and `S124_partA_segments.py` (`sprt_s124_20261112_060554`), `S121_sprt_mate_pvs.py` and `S296_sprt_mate_pvs.py` (`sprt_s296_20261027_000443`), `S267_gauntlet_reading.py` (`s267_gauntlet_20261201_070037`) -- a ruling proposed with its reason: its output final, so its raw input may go once archived and restorable, or its read kept; the five symlinks in `coord/S152` that point into `s267_gauntlet_20261201_070037` ruled the same way; every ruling that would release a unit decided by the owner, asked in DEC-265's form; a unit released only when every script and link that holds it is ruled final; (c) each of the 51 entries the table's section 2 reads `no record` (413.3 MB, 18 under `coord/`) either named by a record that says what run it is and archived by S358's procedure -- built under `.tuning/`, `xz -t` and `sha256sum -c` passed there, the member list held to the manifest, the archive moved and then its sidecar, `sha256sum -c` again inside the owner's folder -- or classed scratch with its reason, one line each under `adocs/data/`; a scratch list names what it lists, so the step says how the script reads it as a class and not as a record; (all) **nothing is deleted by the step**: removal stays the owner's ruling on the re-derived list (DEC-386 (6)); after it, `adocs/data/S358_archive_table.py` re-derives the table, the candidates file and the lists of S358's question, and `--verify` passes on every unit the step makes a candidate, at a stated time; this file names 13 of the units it settles as the script reads a record (all but `coord/S101`, `s380` and `s335`), and an open step's record keeps a unit off the list (`named by open S406`), so the re-derivation that closes the step reads this file as no record, as the script's `EXCLUDE` does S358's files; a rule the script gains carries a case in its self-test, observed red first, and its single-site cuts killed in `S358_script_mutants.py`'s form; the TESTS gate in both builds and the format check green; `DEV_MANUAL.md`'s archive section follows any rule that moves; `MANUAL.md` checked; no `src/` change
touches:    adocs/data/ (the trees' rebuild records, the rulings, the scratch list, and, if a rule moves, `S358_archive_table.py` with its table, candidates file, self-test and mutant table), tests/CMakeLists.txt (the self-test's count, if it moves), DEV_MANUAL.md (the archive section, if a rule moves); the owner's archive folder, new archives only
excludes:   deleting anything; S358's A1 and A2, which are the owner's question already and which this file does not name; the corpora, the pools and what an open step holds (DEC-372 (4), `adocs/data/S358_hold.tsv`); the anchor engines in `coord/S152` (DEC-392 (6)); `coord/S267/RUNNING.md`, the coordinator's; where `fastchess.sh` or `rating.sh` write; `src/`
decisions:  DEC-171, DEC-235, DEC-265, DEC-372, DEC-386, DEC-392
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator (DEC-185)
done:       2026-12-06 18:39 CET, by the implementer in /home/max/ws/chesso-s406 at `ed693f8` (rebased from `86098fd`), nothing deleted. (a) five of the seven trees rebuild from commits and read TREE-SAME by sha256, build outputs apart (`adocs/data/S406_trees_rebuilt.md`); `guards_clone` and `costtree` archived as sources, extracted whole and compared; neither unit a candidate. (b) rulings proposed, none decided, all final but `S124_adjudication.py` (`adocs/data/S406_rulings.md`); the owner's question is the coordinator's to put (DEC-265). (c) the 51 named and archived, none scratch (`adocs/data/S406_unnamed_runs.tsv`; 25 new archives, nine held). EXCLUDE reads this file as no record: self-test 149, its case red first; cuts 170 of 170 killed. Re-derived 18:33 on `ed693f8`: the 51 `archived whole`, no `no record`, `coord/S119_files` `archived in part`, `coord/S406` a 517.4 MB `open` unit only while the fast check's `rv/` sits in it; A1 and A2 S358's line for line, no new candidate; `--verify` OK on the 51 and A1 (61 of 61, 18:35) and A2 (3 of 3, 18:37). TESTS waived in the worktree by the coordinator: the coordinator's gate on the commit runs both builds and the format check on exactly the tree that lands, and that run is the accept's proof; run here instead, no compile: the table's self-test, the prose and citation checks and the format check, green. DEV_MANUAL's archive section follows the rule; MANUAL.md checked, no change. Round two, 2026-12-06 18:51 to 19:05, after the fast check's "not fit": `coord/S101` is no candidate under any ruling (317431319 bytes of files that are not binaries in no archive), so at most thirteen units can become candidates, corrected wherever it read otherwise; `--verify` on those thirteen, every archive read whole: twelve OK at 18:55:00, `coord/S263_files` OK under `--allow-binaries` at 18:56:57; the rule's case holds another step's file a record, red first on the rule widened to its siblings, cuts 171 of 171 killed (Y05, 29 s); the question in DEC-265's whole form, its weakest point DEC-401 (5); the six held by content name their members; step 2 gains `f19b29f`'s 74865-byte bundle as an option. Final reading 19:01 on the tree as it lands: `coord/S406` `not a run`, A1 and A2 S358's line for line, no new candidate. TESTS waived in the worktree as in round one, the coordinator's gate on the commit being the accept's proof; the no-compile checks green again. Round three, 2026-12-06 19:18 to 19:29, after the second check: re-derived from committed outputs and done files, seven of the twelve A1 units were given to an argument-taking script (`sprt_s136`, `sprt_s296`, `s152_second`, `s375_ext_10`, `s152_gauntlet`, `s380`, `s335`), each with where it is recorded; `S347_machine_hours.py` walks `.tuning/` and `git log` and has one literal, so a re-run after a removal silently drops the walked rows, written into its ruling and option A's risk, its proposal still final; the case holds `S407_x.md` a record too, red first on `S40[67]_`, cuts 171 of 171, no row moved; step 2 states the clone's 23 reflog-only commits (S101's guard scenarios) and 7749 loose objects, none in the bundle; `S152_reading.sh` named as the class's instance outside any ruling. Re-derived 19:26, every status as at 19:01. TESTS waived in the worktree as before; the no-compile checks green again.

## Why

S358 archived every run a record names and listed for removal what an archive holds whole, and three classes stayed
out, each for a question its search cannot settle. Two units hold source trees no archive holds: `coord/S119_files`,
828116992 bytes, would read `archived in part` and reads `open` while this file, an open step's record that names
it, stands; and `coord/S101`, 1043001344 bytes, would read `archived in part` but for S347's read.
Fifteen units, 3351924736 bytes with `coord/S101`, are held only because a tracked reading script reads them or five
links point into one; whether each reading is final is a ruling, not a search. And 51 runs under 100 MB, 413.3 MB,
are named by no record, so S358's accept (2) did not archive them and nobody has said what they are. Together about
4.6 GB. S392's cut takes the archive under DEC-235 and removes finished run directories by DEC-386 (6)'s procedure, so
what this step leaves undecided goes to the cut undecided. Filler under DEC-171: none reaches play, the UCI surface or
a reported score.

## Order and price

After S358, before S392's cut. Agent work: reading the trees and the scripts, rebuilding at most seven trees from git
with no compile, and archives built at `nice -n 19` with at most `xz -T6`, checked first against the machine's compile
lock -- at most 1514 MB of trees with their builds and 413.3 MB of runs, minutes each; one question to the owner for
the rulings. No match and no compile window but for the TESTS gate.

## As built, 2026-12-06 17:35 to 18:40, in the worktree at `86098fd`, rebased onto `ed693f8` at 18:30

Every command, its time, its load and its whole output are in the hand-back's `S406_checks.txt`. Nothing was deleted
from `.tuning/` or the owner's folder; 27 archives were added (two in (a), 25 in (c)), each by S358's procedure.

**(a) The trees** (`adocs/data/S406_trees_rebuilt.md`, the comparison `adocs/data/S406_tree_compare.py`). Five
rebuild from commits and read TREE-SAME file by file by sha256, build outputs apart: `src_parent` from `b3a93aa`
with doctest at `ae7a135` (1169 files), `src_A` with `161b9f9`'s two files and `src_AB` with `cc87dfb`'s four (1169
each), `base` from six paths of `b0338b5` (182), `tree` from `4d3edf6` without `adocs/` patched by the two
`patch_tree*.py` beside it (208); S119's own part diffs give `src_A` and `src_AB` again as a cross-check. Two do not:
`guards_clone` equals its scratch `HEAD` `f19b29f` (1296 files, its `.git` of 310484008 bytes not archived) and
`costtree` is that export with three files changed and three absent, `src/evaluation.cpp` being
`evaluation.patched.cpp`. Their sources are `chesso_S101_guards_clone_sources_2026-11-01.tar.xz` (25929440 bytes,
`95633ac7...`) and `chesso_S101_costtree_sources_2026-11-01.tar.xz` (25919628 bytes, `e8fa233c...`), each extracted
whole from the folder at 17:48 and equal to the tree file for file. S347's read of `coord/S101` goes to (b). Neither
unit is a candidate, even under `--allow-binaries`: the table holds by archive, not by commit, and both keep files
no archive holds that are not binaries (33543446 bytes in `coord/S119_files`, 317431319 in `coord/S101`, mostly
`guards_clone/.git`).

**(b) The rulings** (`adocs/data/S406_rulings.md`), proposed, none decided: every reading proposed final
but `S124_adjudication.py`, kept because S126, open, runs it against this run as part A's baseline; the five
`coord/S152` links proposed final (S152's smoke fixtures). If the owner rules them all, twelve units read A1 (1958645760 bytes),
`coord/S263_files` A2 (196071424, 15 binaries), `coord/S101` `archived in part`, and `sprt_s124_20261112_060554`
stays held. No mechanism turns a ruling into the table's reading: proposed as a step. The question is in the
coordinator's lines (DEC-265).

**(c) The 51** (`adocs/data/S406_unnamed_runs.tsv`): each named with its step, what run it is, the evidence and its
archive; none classed scratch, so no scratch list exists to be read as a class. `--manifest` over the 51 took 42 of
them into 25 archives, one per step, 17:55:50 to 17:56:42 (`chesso_S<nnn>_small_runs[_n]_<date>.tar.xz`, `_n` where the
name was taken, the date the earliest start stamp in the group's names, else the earliest last write); nine it
left whole as held, six of them byte for byte the step's committed log under `adocs/data/` and held by (a)'s two
source archives, three by archives S358 found. 51 lines, 413331456 bytes, 18 under `coord/`; every entry's du the
same at 17:58 as at 17:50.

**The script's rule.** `EXCLUDE` gains `^adocs/plan_[a-z]+/S406_`: this file, which names 13 of the units it
settles, is no record; `adocs/data/S406_*` stay records. The self-test plants this file in `plan_todo/` naming a run
S358's step file names, and checks the exclusion over six paths (three plan states, a data file, `S4060_`, a
`tests/adocs/...` path): 149 checks; red first against the script without the line, 3 failures (the run read
`open`, the record listed, the exclusion check). Cuts Y01 to Y04 in `S358_script_mutants.py` (dropped, widened to
data files, unanchored, without the underscore): **170 of 170 killed**, the 166 old rows line for line as before,
in a masked namespace. `DEV_MANUAL.md`'s archive section names what is no record, the count of cuts and S406's
record of the trees; `tests/CMakeLists.txt` says 149 checks. `MANUAL.md` checked: it does not describe the archive
table or `.tuning/`, so no change.

**The re-derivation**, first 18:08 to 18:09 on `86098fd`, then, after S407 landed and the staged change was
re-applied on `ed693f8` (every path's blob as before but `adocs/data/README.md`, S407's rows kept and S406's added),
**18:31 to 18:33 on `ed693f8`**, the table and `--candidates` started together from this worktree with every change
staged and nothing unstaged, this file in `plan_todo/`. Against S358's 13:05 reading: the 51 read `archived whole`
and nothing reads `no record`; `coord/S119_files` moves `open` -> `archived in part`; `coord/S404` `open` -> `not a
run` (S404 closed after S358's reading); `coord/S405` is new and `open`; `coord/S406` is new and `open`, at 18:33 a
unit of 517.4 MB because the coordinator's fast check keeps its working copy (`rv/`) in this step's hand-back
folder. Against 18:09: only that, `coord/S126` named by six more records, all S407's (its done file, four of its
`adocs/data/` files and the README rows naming `coord/S126/landing/`), still `hold`, and `coord/S407` now `done` and named by S407's done file, still `not a run`, which is
right by the table's rules: under `coord/` an entry is a run only if it is or holds a PGN or a console fastchess
wrote, and S407's hand-backs hold neither, so S358's rules neither archive nor list it. A1 and A2, S358's question
lists, are line for line S358's: S406 makes no candidate. **`--verify`**, every archive read whole: the 51 and A1,
61 of 61 OK at 18:35:55; A2 under `--allow-binaries`, 3 of 3 OK at 18:37:59 (on `86098fd` the same, 18:12 and
18:14).

**TESTS.** In the worktree, waived by the coordinator: the coordinator's gate on the commit runs both builds and the
format check on exactly the tree that lands, and that run is the accept's proof. Run here instead, with no compile,
2026-12-06 18:33 to 18:34: the table's ctest command (`python3 -I adocs/data/S358_archive_table.py --self-test`,
149 checks, 0 failures), `tools/plan_prose_check.py` bare and with `--prose`, `--citations`, `--touches`, `--gate`,
`--params`, `tests/test_plan_citations.py` (20 tests) and `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check`, all
green. No `src/` change; no Debug self-play owed (no `make_move`, generator or search change).

## Round two, 2026-12-06 18:51 to 19:05, after the fast check (`.tuning/coord/S406/S406_review.md`, "not fit")

**F1.** The question and `adocs/data/S406_rulings.md` said every unit was archived, binaries apart; `coord/S101` is
not (9782 files that are not binaries, 317431319 bytes, in no archive), so `--verify` cannot pass on it and a ruling
only takes away its hold. Corrected in the question's headline and its *Why*, the rulings file's intro and outcome,
the Done line, the status paragraph and the commit draft: at most thirteen units can become candidates, twelve A1 and
`coord/S263_files` A2 under `--allow-binaries`. **F2.** `--verify` had never run on the fifteen. It does not consult a
hold (it hashes a unit against the archives), so it ran on the thirteen as they stand, every archive read whole: the
twelve, 12 of 12 OK at 18:55:00; `coord/S263_files` under `--allow-binaries`, OK at 18:56:57 (15 binaries). The
question's option A says so, and that DEC-401 (2) asks for it again just before any removal.

**The rule's sibling near miss** (note 1). Widened to `S40[0-9]_` the rule passed the self-test (reproduced on the
round-one script in a decoy). The case now also holds `adocs/plan_todo/S405_x.md` a record: red on the widened rule
in a decoy (1 failure, that case), green as it stands; still 149 checks. Cut Y05 is that widening;
`S358_script_mutants.txt` regenerated by its script in one run, `--jobs 2`, nice 19, in the masked namespace, 18:52:20
to 18:52:49, 29 s: **171 of 171 killed**, the 170 earlier rows line for line.

**The question in DEC-265's whole form** (note 2): options B and C have their risk and what they leave unmeasured;
the recommendation names its weakest point, DEC-401 (5): nine of the thirteen proposed-final scripts take the run
they read as an argument, so "no open step re-runs it" is a search result; seven of the twelve A1 units were given to
one of them that way (counted in round three from the committed outputs and done files; round two said five). The holds by kind (note 3): 25 reasons, 16 through a tied text file, 8 a code literal, one the links. The six
entries of (c) held by content (note 4) now name their two members each, sha256 equal to the file on disk and at HEAD
in both tree-source archives (18:55), and the tsv's header says how one is restored and cites S358's held rule,
`--manifest` and DEC-401 (1); round one's DEC-b is withdrawn for that, and DEC-c moved into proposed step 1. "The
five links final" reads "proposed final" wherever it stood (note 7). Proposed step 2 gains the fact that of
`guards_clone`'s 1228 commits only `f19b29f` is missing from the main repository, and a fourth option, that one
commit kept as a bundle (74865 bytes, made under scratch, verified and fetched there; not in the archive folder).

**The final reading**, 19:00:24 to 19:01:58 on `ed693f8` with this file in `plan_done/`, the tree as it lands, installed as
`S358_archive_table.txt` and `S358_removal_candidates.txt`: the 51 `archived whole` and nothing `no record`, `coord/S119_files` `archived in
part`, `coord/S406` (3.4 MB, the fast check's `rv/` down to 2.2 MB) and `coord/S407` `not a run`; against 18:33
only `coord/S406` moved, `open` with the step in `plan_todo/` to `not a run` with it done; A1 and A2 S358's line for line; S406 makes no
candidate. **TESTS** as in round one, waived in the worktree by the coordinator: the coordinator's gate on the commit
runs both builds and the format check on exactly the tree that lands, and that run is the accept's proof; the
no-compile checks run again here, 19:02:53 to 19:03:04, green.

## Round three, 2026-12-06 19:18 to 19:29, after the second check (`.tuning/coord/S406/S406_review2.md`, "not fit")

**R2-F1.** Re-derived from the committed outputs and done files, per script, not from hold lines: seven of the twelve
A1 units were given to one of the nine argument-taking scripts. `sprt_s136` went to `S296_sprt_mate_pvs.py`
(`S136_sprt_mate_pvs.txt` lines 47, 70, 89, 127). `sprt_s296` went to it (`S296_sprt_mate_pvs.txt` line 42 on) and to
`S121_sprt_mate_pvs.py` (`S121_sprt_mate_pvs.txt` line 465, `S124_sprt_mate_pvs.txt` line 164). `s152_second` went to
`S375_reading.sh` (S375's done file, lines 526 and 801), to `S152_gauntlet_reading.py` as `--beside` through
`S152_reading.sh read second` (`S152_second_reading.txt` line 1; `S152_reading.sh` lines 296 to 305) and to
`S380_causes.py` (`S380_zero.txt` and `S380_o.txt` line 18). `s375_ext_10` went to `S375_reading.sh`
(`S375_ext_10_reading.txt` line 1) and to `S380_causes.py` (`S380_zero.txt` and `S380_o.txt` line 19).
`s152_gauntlet` went to `S152_gauntlet_reading.py` through `S152_reading.sh read gauntlet`
(`S152_gauntlet_reading.txt` line 1) and to `S380_causes.py` (`S380_zero.txt` line 17 and three more outputs). `s380`
went to `S380_stage.sh` and `S380_causes.py` (`S380_ledger.tsv`'s unit paths), and `s335` to `S335_findings.sh` by
`DIR` (`S335_findings.txt` lines 11, 64, 117). `s267_gauntlet` went to `S267_gauntlet_solve.sh`, outside the nine
(`S267_gauntlet_reading.txt` line 7), whose copy under `coord/S267` the reader read; the second check's seven had it
and not `sprt_s136`. No record gives `spsa_s261`, `sprt_s292`, `sprt_s097_v1` or `sprt_s236_v2` to any script.

**R2-F2.** `S347_machine_hours.py` is not literal-only: it finds `coord/S263_files` and `coord/S101` by walking
`.tuning/` for pid files (`S347_machine_hours.txt` rows 17, 127, 128) and its three SPRT rows from `git log`'s result
blocks; only `spsa_s261_20261013_123913` is a literal, read by `os.listdir`. A re-run after a removal would silently
drop the walked rows and stop only on the literal. `S258_reread.py` takes a fixed list of run names, each directory
from its tied pairs file's `out` line, and exits 1 on a missing PGN; `S379_census.py` has its three frames' PGN paths
in code and ends `S379-CENSUS-FAILED` on a missing one. Written into `adocs/data/S406_rulings.md` (the intro and S347's
row) and option A's risk; S347's proposal stays final, its committed table being the reading S372 seeds from.

**Note 1.** The case gains `adocs/plan_todo/S407_x.md`: red in a decoy on the rule widened to `S40[67]_` (1 failure,
that case; the round-two script passes it), green as it stands, still 149 checks. The cut table regenerated in one
run, 19:18:58 to 19:19:34, 36 s: 171 of 171 killed, no row moved, only the header's script sha. **Note 2.** With
its reflog `guards_clone` has 1251 commits, 24 missing from the main repository: `f19b29f` and 23 reachable only from
`HEAD`'s reflog, the scenario commits of S101's guard check on that clone (`adocs/data/S101_sprt_guards.txt` names the
scenarios, none by sha); 7749 loose objects, 282428 KiB. Proposed step 2 says so, and that option (iv)'s bundle
carries none of the 23. **Note 3.** The weakest point names `S152_reading.sh`, given `s152_second` and `s152_gauntlet`
as arguments and outside any ruling (its one hold line is on `coord/S152`), as the instance of the class, with
`S267_gauntlet_solve.sh`.

**Re-derived** 19:25:17 to 19:26:59 on `ed693f8`, because tracked inputs of the table changed: `S358_archive_table.py`
itself (the case), and the records `adocs/data/S406_rulings.md` and `adocs/data/README.md`. Every status reads as at
19:01, the fifteen units' 25 hold lines as at 18:33, A1 and A2 S358's line for line; only sizes moved (`coord/S126`,
not S406's, and `coord/S406`'s hand-back files).
**TESTS** as before, waived in the worktree by the coordinator: the coordinator's gate on the commit runs both builds
and the format check on exactly the tree that lands, and that run is the accept's proof; the no-compile checks run
again here, 19:27:32 to 19:27:43, green.
