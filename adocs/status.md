# Status

Convenience view, rewritten by hand at the end of any turn that changed plan
state. The filesystem beats this file: on disagreement, `plan_current/` wins.
Nothing generates it since moltke v1 (DEC-109), so a stale line here is a
missed edit and not a tool's opinion.

Updated: 2026-12-16, by hand.

## 2026-12-16 22:28: S126 closed; F24 and plan_adversarial-F04 closed; S457 filed with its design (DEC-445), not started, the owner's

- **S126 is closed** (`plan_done/S126_full_refit_after_search.md`, this commit; its stamp was written on 2026-12-12, and the commit waited until 2026-12-16, the agents' usage limit and the machine's shutdown between them): H1 at 8+0.08 on 2026-12-05, landed in `d011b158` by route 4 (DEC-406), its boundary read on `0dca1a57` (DEC-423). DEC-371's six readings were taken at the candidate and recorded in `e1087601`; five are not a finding and the density reading is one, ruled by DEC-444: the refit stays as played. The comment above the piece-square tables was corrected in `f527d633` and points at the provenance record, whose row for the file names T0's fit (object identity 21 of 21 objects in each build, bench 4299093 in both, `search_bench.py` identical to the parent at depths 9 to 12; `S423_findings.py --rev HEAD` rows 101, missing 0). Both commits' gates read 107 of 107 in each build, none skipped. The boundary's and the close's runs are in the owner's archive as two `tar.xz` files, each verified there by `sha256sum -c`.
- **S457 is filed and not started** (`plan_todo/S457_density_refit_candidate.md`, part IV of the Open list): the full-density fit of S126's density reading as a candidate against HEAD, guarded on fresh games and decided by one SPRT. DEC-445 records the design it is filed with, seven rulings of the coordinator, and starts nothing. Whether it is played before the release is the owner's, because DEC-392 (1) made S126 the release's only strength work and DEC-394 (4) made the next fit of the hand-crafted evaluation phase three's. **The question was put to him on 2026-12-12 and is not answered**: played before the release, carried to phase three, or dropped; and, if carried, whether its files stay on disk. Until he names it, S457 does not start.
- **What S457 keeps on disk:** DEC-444 (5) keeps the density stage's outputs, and `adocs/data/S358_hold.tsv`'s `s126` row now holds S126's run folder whole while S457 is open; S439 removes nothing of it.
- **Audit:** `2026-09-10_adversarial-F24` and `2026-12-01_plan_adversarial-F04` are closed by S126; only their `Status:` lines moved.
- **Two comments on the evaluation's clamp**, found by the close's fast check and not this step's, are carried by dated amendments to the steps that own them: the false clause in the comment above `expensive_score` in `src/evaluation.cpp` by S386, the block in `src/evaluation.hpp` that stops at 275 by S444. Neither is reachable in play or moves a score (DEC-171).
- **In `plan_current/` now:** S385 and S403. S403 waits for a day session on the MacBook (item (14), and (13) once S420 lands).
- **Next on the machine:** S420's runs, about three hours on an idle machine, then its fast check, gate and commit; then S351 and the `src/` fillers in the Open list's order. No strength run is scheduled.
- **Worktrees:** S126's own are removed at this close, each one's staged text saved first, but `chesso-s126r` (branch `s126r`): it holds drafts from before route 4 that are in no commit, and its removal waits for the owner's word.
- **For the owner, none blocking:** the S457 question above; `chesso-s126r`; DEC-442 to DEC-445 are the coordinator's and his to reverse; fourteen commits wait for his push after this one.
- **Next free ids:** S458, DEC-446.

## 2026-12-11 23:35: S126's six close readings recorded; the density reading is a finding, ruled by DEC-444 and filed as S457, which waits for the owner

- **All six readings taken** by `adocs/data/S126_close_readings.sh` on `2b1d30a2`, after the pre-registration and behind builds proved to be HEAD's candidate. Five are not a finding: K at the candidate 1.3076 against 1.3083 reproduced (scale ratio 1.0005); the engine's exact held-out loss 0.079375 (start 0.081200, gain +0.00182498 +/- 0.00011482); `audit-check: pass` (rank 1084, nullity 47); C2's five pairs at fresh e +0.00000567 +/- 0.00000196, past one error, so not at flat gain by the rule read whole (the queen's three read flat: C3 collapses them alone, C1 holds them with the queen's 21 to 24, both deciding nothing); 43 groups, 0 zeroed, 0 frozen moved.
- **`density` is a finding under DEC-371 (1).** The landed fit's own command on every admitted qs row of the same 132716 training games (14550543 rows, 109.6 a game, against 6064697 capped at 46 a game) ran 21:48 to 23:06 and stopped on patience at best epoch 4400. On the early stop's file the engine's exact score reads 0.078629 against the landed fit's 0.079375: d = +0.00074526 +/- 0.00010566 by game, past m = 0.000082. It is a held-out loss and not strength; the same file stopped each fit and reads both; that file is itself a view at about 111 rows a game, so the reading cannot tell "more rows" from "a weighting of games nearer the view's"; one fit from one start.
- **DEC-444 rules it** (the coordinator's, the owner's to reverse): the landed refit stays as played and S126 closes on it; nothing lands on a loss figure; the finding is filed as S457, the full-density fit as a candidate against HEAD, guarded on fresh games and decided by one SPRT. **S457 is not started**: DEC-392 (1), the owner's, made S126 the release's only strength work, so whether S457 is played before the release is put to him; until he rules it is carried out of phase one by name (DEC-394). Its step file is being written from a design pass and lands with its Open-list entry.
- **In the tree with this commit:** the readings in S126's step file with what each does not show, the two consoles and the movement table in `adocs/data/`, K per phase copied from the selection's record, the truncation bound's sentence, three stale sentences corrected in the two manuals, and the provenance record's row for `src/eval_tables.hpp` brought to the landed fit. The fitted header of the density run is not tracked; the step file names it by sha256 and the run's outputs are kept whole.
- **S126 stays in `plan_current/`**: owed are the comment above the piece-square tables (a comment-only commit with its identity proof), the `done:` stamp and the two archives.
- **Fast check:** part one "fit" at its second round (its first found the collinear reading worded past the rule and the comment's history paragraph misleading); the density reading and DEC-444 read in a third.
- **Also tonight:** S420 is carried over the merge as text and fast-checked "fit to run"; its runs, about three hours on an idle machine, follow S126's commits.
- **Next free ids: S458 (S456 is S420's filler, S457 the density candidate; neither file is in the tree yet); DEC-445.**
- **For the owner, one question, not blocking the close:** whether S457 is played before the release (DEC-392 (1)). It is put to him whole with its costs once the design pass has them.

## 2026-12-11 23:08: S403's accept (5) green on the workstation; `DEV_MANUAL.md` names the Mac's bash 3.2 reading; S455 filed; S403 waits for the MacBook

- **Accept (5), the workstation's half, green** at `1abe4024`, read in a worktree of its own: `build` 107 of 107 in 521.9 s, `build-tune` 107 of 107 in 456.4 s, none skipped; `./clang-format.sh --check` 0 with clang-format 22.1.8; `bash tests/test_gate_script.sh tools/gate.sh tree` 0 in 4.2 s. It agrees with the merge's gate. The record is `adocs/data/S403_workstation.sh` and `.txt`, from the second of two runs; the first run's output is not in the tree, and the step file names the script's edits after the recorded run and the two lines that lost a trailing blank by hand.
- **S440's five points, read on bash 5.2, GNU tools, ext4 and Python 3.12:** (1) mawk 1.3.4 and BusyBox awk read both guard programs as meant, on the checkout and on one plant each; the fastchess parts take 3.0 to 6.9 s directly, `all` 23.5 s. (2) `names` to `names4` take 5.2 to 9.6 s directly over 1139 names; the refusal line is 79188 to 82616 bytes and the read loop holds it. (3) S358's self-test: 150 checks, 0 failures. (4) Each C1a stat ends a line of `S380_zero.txt`, and `pearson()` is at most 1.1e-16 from Python 3.12's `statistics.correlation`. (5) `strays` is green with `PYTHONPYCACHEPREFIX` unset. The MacBook's three skips run here green.
- **`DEV_MANUAL.md`, written here from the MacBook's tracked record:** the gate's INT/TERM/HUP sentence and case 72's sentence name the bash 3.2.57 reading (`adocs/data/S403_probe.txt`, `S403_readings.txt`); the `trap -p INT HUP` advice and the sentence on cases 64's and 72's preconditions say that bash 3.2 prints nothing for a signal ignored at entry, so the check cannot tell there. That closes, by the coordinator's ruling, the point the step file's "After S440" section had put to the owner: a document corrected to a recorded reading, his to reverse.
- **S403 stays in `plan_current/`**, no stamp: owed is item (14), `test_tuner_gradient` Debug and Release on the MacBook on a tree holding S422, and item (13) once S420's landing writes it. Both need the MacBook.
- **S455 filed** (filler, DEC-171, documents only, after S428 in the Open list): `DEV_MANUAL.md`'s paragraph on what case 74's rows do not hold states counts the tree has outgrown (1100 against 1139 names, two step files against three) and a 1028 that matches no commit; the test's comment on the refusal line's size is stale too. Nothing is red: the rows read the index when they run.
- **Fast check:** three rounds, "fit" at the second; the third added the step file of S455 and one wording fix. Its first round found the hand edit of the record unrecorded in the tree and the two `DEV_MANUAL.md` sentences still owed; both are in this commit.
- **Not in this commit, on the machine tonight:** S126's five short close readings ran after the pre-registration (21:43 to 21:47), none a finding; the sixth, `density`, ended at 23:06 on a patience stop at epoch 4400 as **a finding** under DEC-371 (1): d = +0.00074526 +/- 0.00010566 against m = 0.000082. The readings, the ruling on the finding and the stamp come with S126's close. S420 is carried over the merge as text and fast-checked "fit to run"; its runs (about three hours on an idle machine) are owed before it lands.
- **Next free ids: S456 is taken by S420's filler (not yet in the tree), so S457; DEC-444.**
- **For the owner, none blocking:** S403's items (13) and (14) need a day session on the MacBook once S420 has landed and he has pushed; eleven commits wait for his push with this one.

## 2026-12-11 21:19: S126's six close readings pre-registered with their script; the density rows narrowed before any run (DEC-443)

- **Pre-registered (this commit).** The six readings DEC-371 asked of S126 and its landing did not take -- K at the candidate, the exact-score loss, the feature audit, the after-fit collinearity check, the movement table, the density reading -- are written into S126's step file ("The readings at the close, pre-registered") with what each outcome means, and `adocs/data/S126_close_readings.sh` takes them, one stage each. Only its `inputs` stage has run: 29 of 29 pinned inputs hold their sha256. No outcome re-opens the H1 or moves a shipped constant; a finding goes to the coordinator.
- **The fast check, three rounds.** Round one, not fit: as first written the density file held rows on positions of S122's held-out views, which the tuner refuses ("nothing fitted") and which S122's own preparation had dropped from the corpus, so the night's fit would have ended refused after about three minutes; the fit's command was read without a digest; the collinear rule's text was not the form the code computes; two stages could swallow an error. Round two, fit: each fixed, the new filter run by the reviewer in scratch on synthetic data and on the pool's first million rows (every count as predicted, no kept row on a view position). Round three: wording and the row estimate, now a range.
- **DEC-443, by the coordinator, the owner's to reverse:** the density file is every qs row of the training games that the corpus's own preparation admits: DEC-373's 406 games and rule H's `corpus` and `pool` sets leave, then every row on a position of the three validation views, by the tuner's own key, then any game without a row in the landed fit's corpus. It narrows DEC-371 (1)'s "every qs row". About 14.5 M to 15.03 M rows (inferred).
- **Next, the coordinator's runs:** both builds rebuilt at HEAD (the script refuses the stamps they carry now); the chain `inputs k exact audit collinear movement`, about 15 minutes; then `density`, 1 h 7 m to 1 h 35 m on a patience stop and 3 h 51 m to 4 h 40 m on the 20000 cap, started tonight; on a cap stop, `density80000` in a night, at most 15 h 26 m to 18 h 43 m. No gate and no agent's compile runs beside the fit.
- **Then S126's phase B:** the readings into the step file, `adocs/data/S126_movement.txt`, K per phase and the slope copied from the selection's record, (7)'s truncation sentence, the comment of `src/eval_tables.hpp` corrected (comment only; its held-out line is 0.081218 to 0.079386, the start at margin 300), the stamp.
- **In progress beside it:** S403's accept (5) on the workstation, its implementer taking the readings in its own worktree; its record is committed after the fit, since a gate does not run beside one. S420 waits for the machine.

## 2026-12-11 20:07: the merge is committed, its gate green at 107 fast entries; the refactor's first step is S454 (DEC-442)

- **The merge is `a841f010`**, gated on the workstation from 19:49 to 20:06: 107 of 107 fast entries in `build` and in `build-tune`, none skipped, none failed, the format check 0 with clang-format 22, bench 4299093. The count is the workstation's 104 and the MacBook's three new parts of `test_fastchess_script`. A fast check read the merged tree before the commit: fit, both sides whole in each of the seven merged files; it found one false sentence in the commit's message, corrected before the commit, and four inexact ones in the section below: three are corrected there in this commit, and the fourth, on S420's overlap, is answered by the bullet on S420 here.
- **That gate is S403's accept (5) on the workstation, and it is not yet written into S403's step file.** The step that writes it also takes the five points S440's step file lists "for the workstation to check first". S403 then stays in `plan_current/` for item (14), which needs the MacBook, and for item (13) once S420's landing writes it.
- **The refactor's first step is S454, by DEC-442** (the coordinator's, under the owner's leaving the merge to it, and his to reverse). It was S440 in S423's filing; the MacBook's S440 keeps its id, being pushed, done and named in tests, `DEV_MANUAL.md` and two decisions. Renamed: the step file, the Open list's entry and the lines of `plan.md`, S386, S441, S447 and S450 that named it. Not edited: S423's record and the sections of this file the workstation wrote on 2026-12-10, where "S440" is the step now S454 and "S440 to S450" is S454 and S441 to S450; in the sections written on the MacBook S440 is the Mac's step, and the section on the merge, three sentences of which this commit corrects, names both.
- **Ids:** the next step id is S455, the next decision DEC-443; DEC-425 to DEC-439 stay unallocated.
- **S420's diff overlaps the MacBook's commit in seven files**, not only the split test: `DEV_MANUAL.md`, the data index, `adocs/data/S379_oracle.py`, `S380_causes.py`, `S385_provenance.py`, `tests/test_fastchess_script.sh` and `tests/test_gate_script.sh`. Both re-pinned S385's row R101 to different bytes, so S420 pins the combined file; its `touches:` names S403's step file at its old place in `plan_todo/`. Its implementer carries it over the merge and reads its suite again before the review.
- **For the owner:** (1) DEC-442 is his to reverse, before the push if he would rather the MacBook's step moved; (2) how two machines take ids at once: the ranges DEC-440 gave by word did not hold, because an allocation that is not pushed is invisible to the other machine; (3) S403's item (14) on the MacBook; (4) the points of the MacBook's sections below, the `clang-format.sh` pin first.
- **Next:** S403's accept (5) recorded; S126's owed readings (a fit of one to five hours, for the night) and its close; S420 over the merge, its review and commit; then the Open list.

## 2026-12-11 19:50: the MacBook's commit merged; two steps hold the id S440 until the next commit; S403's accept (5) is this merge's gate

- **Merged:** `aac4f667`, the MacBook's one commit (S440 closed, S403's record), into the workstation's line at `18481a4f`, seven commits past the tree the Mac had. Five documents conflicted and no code: the data index, `decisions.md`, `plan.md`, this file and S403's step file. Each keeps both sides whole: the workstation's rows and decisions first, the Mac's after; the Done list's five are S440, S374, S423, S422 and S419 by their closing times, so S129 leaves it; the sections of this file are set by their times. `DEV_MANUAL.md` and `tests/CMakeLists.txt` merged without a conflict.
- **S403's step file is the MacBook's, in `plan_current/`**, and the workstation's item (14), S422's gradient test read on the MacBook, is at its end under a heading that says where it stood. **(14) is not read: the Mac's session did not have it, and it needs the MacBook once more.**
- **Two steps are named S440 in this commit.** The MacBook's is done (`plan_done/S440_fast_suite_green_on_macos.md`). The workstation's is the refactor's first, not started (`plan_todo/S440_refactor_search_and_tt_comments_dead_code.md`), allocated by S423 on 2026-12-10: DEC-440's Consequences left S422 to S439 to the workstation, which had reached S453 unpushed. The next commit gives the workstation's the id S454 and records why as a decision; until it lands, the Open list's entry 41 and the ranges that reach it are the refactor's, and the Done list's entry and S403's are the Mac's.
- **Ids after the merge, by DEC-440's Consequences:** the next decision is DEC-442, and DEC-425 to DEC-439 stay unallocated; the next step id is S454.
- **S403's accept (5)** is the gate of this merge commit: the first on the workstation that holds the MacBook's forms, on bash 5.2, GNU tools, ext4 and Python 3.12. Its reading, and the five points S440's step file lists "for the workstation to check first", are written into S403's step file by the step that takes them, not here.
- **Not yet carried over the merge:** S420's diff, handed back on `0dca1a57`, edits the tests the Mac split (`tests/test_fastchess_script.sh` is four parts now); its implementer moves it before its review. S126's owed readings touch nothing the Mac changed.
- **For the owner, open from the MacBook's sections below:** `clang-format.sh` pins 23 and both machines run 22 by override; `DEV_MANUAL.md`'s `trap -p INT HUP` advice holds on bash 5.2 only; `test_ledger` at 54.7 to 54.9 s of 60 on the Mac; the Mac's `.moltke.local.md` without an archive path or a throughput; one old stash there.
- **Next:** the rename and its decision; accept (5) recorded in S403; S126's readings and close; S420's review; then the Open list.

## 2026-12-11 15:00, on the MacBook: S440 closed, the fast suite green on macOS; S403's record committed with it, one item owed on the workstation

- **S440 is closed** (this commit). On the MacBook the fast label reads 106 of 106 in both builds with three skips (`test_s380_stage`, `test_s380_stage_run`, and `test_s152_void_anchor` by the owner's ruling), the format check 0 with clang-format 22.1.8, the gate test's `tree` part 0, and once more 106 of 106 in a fresh clone that is left without bytecode. `test_fastchess_script` is four parts, 22.8 to 29.5 s of 60. No `src/` change, `tools/gate.sh` unchanged, no mutant table (DEC-440).
- **The fast check, one round: fit, three findings, applied.** A precondition the `sides`, `builds` and `bounds` parts lost in the split (that case 1's run reached fastchess) is back, proved red first; two sentences of `DEV_MANUAL.md`. By the coordinator before the commit: `pearson()`'s three error strings put in the project's words (they were CPython's), and S385's pin R101 moved to the edited `S380_causes.py` after its diff was read whole.
- **One commit holds S440 and S403's record**, not two: the shared documents, the data index and DEC-440 describe both, and the record could not be gated green without the fixes.
- **S403 stays in `plan_current/` with one item owed: accept (5)'s gate on the workstation**, the first gate run there after the pull. It is also the first reading of every form S440 wrote on bash 5.2, GNU tools, ext4 and Python 3.12; S440's step file lists what to check first, and `test_s380_stage` and `test_s380_stage_run`, skipped on the Mac, run the edited `S380_causes.py` and `S379_oracle.py` for the first time there. A red there is fixed there, by its own failing test.
- **For the owner, open:** (1) `clang-format.sh` pins 23 and both machines now run 22 by override; (2) `DEV_MANUAL.md`'s advice to check a shell by `trap -p INT HUP` holds on bash 5.2 only, bash 3.2 prints nothing for a signal ignored at entry; (3) `test_ledger` reads 54.7 to 54.9 s of its 60 on the MacBook, on battery; (4) the Mac's `.moltke.local.md` has no archive path and no measured throughput; (5) one old stash on the Mac, `WIP on achesso: 80ad32a`, not this session's.
- **Ids:** S440, DEC-440 and DEC-441 were taken on the Mac out of sequence by the owner's word; after the merge the next free ids are one more than the highest of the two trees.

## 2026-12-11, on the MacBook: the owner's rulings on S403's reds (DEC-440); S440 in progress; clang-format 22 installed on the Mac

- **The owner answered the two questions of the section below, and four more, one at a time (DEC-440):** the reds are fixed first and the record committed on the Mac after, every commit gated; one batch step, **S440**, one implementer and one fast check, no mutant table; R4 by splitting `test_fastchess_script` into parts, no `TIMEOUT` moved; R6 by a fixture independent of directory blocks; R9 by clang-format 22 on the Mac.
- **R9 is closed, no tree change:** Homebrew `llvm@22` 22.1.8, the workstation's version, is installed and reached as `~/.local/bin/clang-format-22`; `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` exits 0 on `c1f26a2`, and with 23.1.7 it exits 1 as S403 read. The Mac now has a `.moltke.local.md` saying so. **Open point for the owner:** `clang-format.sh` pins 23 and no machine of the project runs 23.
- **S440 is in `plan_current/`**, started 2026-12-11 by one Opus 5.5 subagent at effort high (DEC-405): R1 to R8. S403 stays in `plan_current/` beside it, its record uncommitted until S440's gate is green; then S440 is committed, then S403's record.
- **S440's first round, 2026-12-11 11:27 to 12:30:** R1 to R6 green on the Mac; `test_fastchess_script` is four parts (`refs`, `builds`, `sides`, `bounds`), at most 29.3 s of 60 with signing on, 106 fast entries per build. Two stopped and put to the owner, who ruled (**DEC-441**): R7, `test_s152_void_anchor` exits 77 without `/proc` (the Mac no longer runs its checks; the two S152 scripts are not edited); R11, a red R8 had hidden, the oracle self-test's `BrokenProcessPool` under macOS's spawn, closed by an explicit fork context in `adocs/data/S379_oracle.py`. The implementer is resumed on those two, the data index's rows and the final suite. Seen and not S440's: `test_ledger` at 54 to 55 s of 60 on the Mac.
- **Ids taken on the Mac are out of sequence by the owner's word:** S440 and DEC-440. S422 to S439 and DEC-406 to DEC-439 are the workstation's; after the merge the next id is one more than the highest of the two trees.
- **Still owed:** S440's fast check; accept (5) of S403, the gate on the workstation, which is also the first reading of S440's forms on bash 5.2, GNU tools and Python 3.12.

## 2026-12-11 09:53: S374 closed: the boundary's three runs read; both drift points below their bands by S199's rule (DEC-423); S126 stays open on DEC-371's readings; S453 filed

- **The boundary's three runs played on `0dca1a57` from 03:43 to 09:00, each 2000 games, 0 forfeits, node-rate bins `STANDS`, one candidate binary held by its sha256.** Far point 4 against `1680439`: +355.35 +/- 19.82 Elo, nElo 508.86 +/- 15.23. Near point against `81db9a3`: +66.46 +/- 11.67, nElo 88.90 +/- 15.23. At 32+0.32 and Hash 64 against `1680439`: nElo 551.09 +/- 15.23, 1.083 +/- 0.044 of the 8+0.08 nElo (S267's same pair read 1.055 +/- 0.047). Estimates, never verdicts and never a rating (DEC-108, DEC-202 (3)). The rows are in `adocs/data/S267_drift.tsv` and `adocs/data/S374_drift_near.tsv`, appended after the third run; the trimmed logs, forfeits and bins are in `adocs/data/`.
- **By S199's rule both drift points read below their bands, the far one by much and the near one by little; DEC-423 re-measures nothing more and gives no cause.** Far: expected 417.19 (point 3's 334.88, S369's +0.78, S126's +81.53) +/- 27.38, a band of 389.81 to 444.57; the point is 34.46 under its lower edge, so the rule names S126 and then S369 as suspects and asks for a decision on what to re-measure. Near, in the same form with the reference against itself as the previous point: expected 82.31 +/- 11.67, a band of 70.64 to 93.98; the point is 4.18 under its lower edge and 15.85 short of the sum, a sum of SPRT estimates that early stopping biases upward (DEC-063). The two instruments read the same increment 45.99 apart against a combined +/-29.76. A re-run of either verdict alone would be one more reading of the near kind and could not settle that disagreement, so nothing more is re-measured; neither instrument is taken as the right one, and the disagreement goes to the owner's question and to the next boundary. DEC-423 is the coordinator's under the owner's delegation; the owner may reverse it.
- **S374 is done.** The near point's half-width, 11.67, is inside the +/-12.3 fixed before the run, beside 27.38 for the same increment read by difference: the near pin is kept as the increment's instrument. **The question on moving the drift pin went to the owner and he answered the same day: A, both pins are kept at the next boundary that takes the point, and he looks at it again later (DEC-424)** (S374's step file, "Choice (a), for the owner: moving the drift pin (DEC-265)", has the three options). `DEV_MANUAL.md` names both pins and says how a boundary's readings are run again.
- **S126 stays open.** Its close's walk of the accepts found readings DEC-371 pre-registered and nobody took: (1)'s density reading, (4)'s K re-read at the candidate, (7)'s exact-score loss and `feature_audit` at the candidate, and no tracked record of (5)'s after-fit check or of the per-group movement table. The coordinator's ruling: all are read before the stamp, none dropped. `adocs/data/S126_close_readings.sh` is written and staged in the implementer's worktree, six stages, about 15 minutes for five and one fit for the density reading (1 h 10 m to 1 h 36 m on a patience stop; over four hours on the cap, then at night). Also owed at the close: K per phase and the slope from `scale.txt`, the truncation bound sentence, the provenance comment above the piece-square tables in `src/eval_tables.hpp` (it still names S083's fit), and the runs' archive `chesso_S126_boundary_2026-12-11.tar.xz` (built and verified by the coordinator; it goes to the owner's archive at S126's close).
- **The fast check took three rounds on both diffs.** Round two found the coordinator's first draft of DEC-423 building the near point's band with the verdicts' own intervals, which S199's form does not take, and reading the point as inside; the decision and both step files were corrected. Round one found the far point's pre-registered reading by S199's rule unwritten, accept (4) of S126 marked as holding with one clause unmet, a launch time given as the first game's in S374's stamp and a false sentence in `DEV_MANUAL.md`; every figure, the three logs byte for byte and the forfeit and bins readings were confirmed.
- **S453 filed**, a filler in the harness batch beside S451: a boundary's launch script holds the toolchain `PATH` resolves and compares the candidate's cmake lines with the reference's itself. On 2026-12-11 the coordinator did both by hand (every tool under `/usr/bin`; ten cmake lines equal). S451's count and the name of S126's candidate are corrected.
- **Next:** S420's mutant table holds the machine now; then S126's readings and its close; then S351 and the `src/` fillers. **Next free step id: S454. Next free decision id: DEC-425.**

## 2026-12-11 03:24: The standing re-derived at 69 rows; S126's boundary runs pre-registered (S374 part one); S451 filed; DEC-422

- **`plan.md`'s "Where chesso stands" and "What this costs" are re-derived at the ledger's 69 rows, the last S126 (`d011b15`), and the ledger's table regenerated, as S359's rule has it for the commit after a verdict.** Since the landing HEAD plays the refit (bench 4299093); the certain rating (DEC-389) stays `0178dd8`'s dated reading. Fourteen H1s have landed a gain at the harness since `1680439`, +451.29 summed in point estimates that early stopping biases upward (the search +103.16, the evaluation +348.13). The path to the version is priced at 86.9 / 105.9 / 150.5 machine-hours, low / middle / high, and 96.5 / 120.2 / 171.2 with S447 and S448 on the owner's word; its largest items are S389's gauntlet and S450's SPRT with its mutation pass. The full mutation pass is priced twice, S450's on the refactored tree and S388's on the tree S387 leaves, as both step files say; one pass would save 12.9 / 14.9 / 17.7 hours and is a question for S388's start.
- **S374 is in progress and its part one is landed: the three runs at S126's boundary are pre-registered before any game.** `adocs/data/S126_boundary.sh drift` (DEC-258 (3)'s point, HEAD against `1680439`), `adocs/data/S374_near_drift.sh near` (the same binary against `81db9a3`) and `S126_boundary.sh ltc` (DEC-202's reading on the first pair at 32+0.32 and Hash 64), in that order on this commit: 57 m, 57 m and 3 h 45 m at the measured throughputs. Each side is held by its sha256, the candidate's across the three; each run refuses a harness or build recipe moved since `81db9a3` and any variable a configure or a build reads from the environment. No tracked file changes from the first launch to the last run's end, both rows are appended after it, and a stopped or void run restarts from zero. None is a verdict or a rating (DEC-108, DEC-202 (3)).
- **The fast check took two rounds.** It rebuilt both pinned references with today's toolchain at another path, byte for byte their recorded sha256, so the candidate is compiled as they were; it found the run sheet writing a series row between runs, which would have stopped runs 2 and 3 before a game, the candidate's build open to the caller's environment, and a resume rule no decision covers; all three are fixed and its notes taken.
- **Found by S374's implementer, DEC-422 and S451: `git rev-parse --short` prints eight hex digits here since 2026-12-10.** `fastchess.sh` names its cached builds and the build stamps its binary by that string, so a `REF=<seven digits>` run rebuilds its reference with another stamp and no build recorded before then can be held to its sha256. The two boundary scripts export `core.abbrev=7` through git's environment and leave `fastchess.sh` unchanged (DEC-422, the coordinator's under the owner's delegation; DEC-421). S451 files the general fix in the harness batch, under its one A/A: no figure a run printed is wrong, and by its implementer's reading of `tools/gate.sh` a verdict's block passes with either spelling.
- **Next, the machine alone, no commit, no compile and no agent until the third run ends:** the three runs, then both rows and S374's part two, then S126's close. S420's mutant table follows. **Next free step id: S453. Next free decision id: DEC-423.**

## 2026-12-11 02:57: S126's refit landed on its H1 by the owner's route 4; the boundary's three readings are next

- **S126's refit is landed (this commit), `src/` byte for byte as its SPRT played it: bench 4586026 -> 4299093 in both builds.** The run read H1 on 2026-12-05 after 742 games in 22 minutes, nElo 109.03 +/- 25.00, Elo 81.53 +/- 19.41: an early stop, biased upward (DEC-063), not a rating and not the effect. 1131 of the 1149 shipped constants are refitted in one fit; 18 stay frozen (mop-up's 6, the linear five's 10, the curve's two defender inputs). The log, the played diff and the readings are under `adocs/data/` (`S126_sprt.log`, `S126_candidate.diff`, `S126_goldens.txt` sections 14 and 15).
- **It landed by the owner's route 4 (DEC-406):** S422's row-by-row difference first, then DEC-316's one fixture pair for parameter 1132 by `S126_gradient_rows.cpp`, and S124's and S102's coverage programs' flat clause scoped to their own families, the whole range still asserted by S126's coverage program and by `test_tuner_gradient`. Two goldens moved, each by its script on the 134-row fixture: `CLAMP_PUSH` 50 -> 80, `ADAGRAD_HOLD_STEP` 1 -> 2. `test_tuner_gradient` is green in the five configurations (GCC Release, Debug and portable, clang Release and Debug), the gradient case at 4.0576e-8 against 1e-6 (`adocs/data/S126_route4_tables.txt`).
- **What was run on the landing tree before the commit gate:** the seven coverage programs and both gradient-rows programs reproduce their blocks; M06a and the six phase-2 mutants die (7 of 7), S422's m1 and m2 in all five configurations; of 84600 planted errors of 1.5e-6 or more the row-by-row form reads none green; `gate_extra.sh` whole, `GATE-EXTRA-DONE 6 stages 2947 s`. The Debug self-play is the one taken on the staged tree of 2026-12-05; `src/` is unchanged since.
- **The fast check took two rounds and read `src/` as the played code** (tree `da365d56`, the candidate diff's over `162777c`; bench 4299093 in the release and the tune build) **and no test weaker**: every changed line under `tests/` is a golden moved by its script, a fixture row picked by its script, the threats plant's budget or its timeout. Its plants in the tuner's gradient (a flat column, a sign, a factor of two on one family, 2e-6 on columns 1132 and 1163) are each red in GCC Release and Debug. Round one found three tracked statements wrong (the anchors' script, ruling A dated 2026-12-05 in two data programs, a sentence on the fixture's order); round two reads them fixed.
- **The rated engine is still `0178dd8` (bench 4586026); HEAD now plays the refit.** The certain rating (DEC-389) is that engine's dated reading and says nothing of the refit; the release is rated alone (S389). `plan.md`'s "Where chesso stands" and "What this costs" are re-derived at the ledger's 69 rows in the next commit, as S359's rule has it.
- **Coordinator's reading at the landing, no recorded decision: the DEC-202 reading at 32+0.32 is not ruled out and is taken.** `plan.md` ruled it out only if the paste moved no pruning or reduction parameter's value, to be confirmed at the landing; the landing moves `LAZY_EVAL_MARGIN` 275 -> 300 in `src/search_params.hpp` (DEC-371 (6)), a margin's value, so the ground does not hold as written. 2000 games at 534 an hour, about 3.75 hours, beside the release's gauntlet of about 31.
- **S399 is filed by the landing** (the tuner's game split reads datagen's game id; three merges in S126's corpus, no re-fit): a filler beside S365.
- **S452 is filed by the landing: the goldens' scripts run as written.** The fast check found `adocs/data/S192_anchors.py`, the script of nine goldens, never brought to the refit: it read 1 of 10 with every gate green, since no gate runs it (now 10 of 10). The table that would have caught it, every golden under `tests/` the landing moves with its script's output (20 sites, 22 programs, `S126_goldens.txt` section 15), showed two scripts that no longer run as written, `S124_phase1_plants.sh` and `S122_killer_slots.cpp`'s guard side; their goldens were re-derived by a hand step, recorded there. A filler beside S394.
- **Next, S126 stays in `plan_current/`:** the next commit carries the re-derivation, S374's launch script and pre-registration and the boundary's script; then, on that HEAD with the machine alone and no commit between, DEC-258 (3)'s drift point against `1680439`, S374's near point against `81db9a3`, and the 32+0.32 reading; then S126's close. S420's mutant table follows. **Next free step id: S453 (S451 is filed with the next commit). Next free decision id: DEC-422.**

## 2026-12-10 23:21: S423 closed: the refactor's rules, record, proof tool and eleven steps (S440 to S450)

- **S423 is closed (this commit): the refactor of `src/` has its rules, its record and its steps (DEC-408). No line of `src/` changed.** `DEV_MANUAL.md` gains "Code style of the engine (`src/`)": the owner's words quoted, fifteen rules, each with a line of `src/` it keeps and one it removes, each clause traced to his words, his six answers or the proposal he ruled on. `adocs/data/S423_refactor_analysis.md` is the record, every count re-derived at `2f874677` by the scripts beside it: `src/` 22904 lines, 8945 of them comment; 265 mutants anchored on source text, 7 on comment text; 33 citations into `src/` from pending steps.
- **`tools/object_identity.py` proves a comment-only commit:** every `src/` object of the release and the tune build byte-identical, both sides built at one path, plus the tokens of each changed file; `test_object_identity` is the 104th fast test (six cases). It does not see the Debug build, where each assert carries its line.
- **Eleven steps are filed, S440 to S450;** S386 is the refactor's step 3, widened by a dated amendment. S440 (the search and the table) and S441 (`leaf_walk` out) start after S126's landing and S351; S442 to S445 wait on the pending `src/` steps each names; **S446 is the checkpoint: its result and a bench reading are shown to the owner, and S447 (the long functions' structure) and S448 (efficiency) start on his word;** S449 is the style test, S450 one `{-5, 0}` non-regression SPRT, 41861 games at the midpoint.
- **The fast check took three rounds.** The census of what the engine does not reach had called test-only two things the engine reads (`CHESSO_PROJECT_SEED`, folded into `init_zobrist`; `outpost_score`, read at compile time): it now reads the tune and Debug links, folded constants and compile-time reads, and the definition of every one of S446's 63 candidates is blanked in a scratch clone and its unit compiled (0 fail); the link of the engine alone, which is what shows a symbol is not needed, is S446's accept on the real tree. Two rule clauses that were neither the owner's nor the proposal's, and went against his 2025 code, were dropped.
- **Coordinator's rulings, none a recorded decision:** the support library for test- and tool-only code lives under `tools/support/`, not under `src/`, which holds what ends in the engine (`tools/mutation_check.py` is widened in S441); the owner may overturn it at the checkpoint. S311 to S313 are not retired: their `src/` part is the refactor's, and what is outside `src/` stays parked under DEC-342; the comment steps carry S312's clean-reader review and its stop rule. The `STYLE` rule for `AGENTS.md` is drafted and goes into S437's diff. The bench's quiet baseline: six runs, sd 0.63 %, range 1.91 %, under DEC-266's 2 % floor.
- **In progress:** S126's landing (goldens re-derived, `CLAMP_PUSH` +80; the five configurations and the gates to come). S420 waits for the machine. **Next free step id: S451. Next free decision id: DEC-422.**

## 2026-12-10 22:23: S422 closed: the tuner's gradient test takes its differences row by row; S126's landing follows

- **S422 is closed (this commit): `test_tuner_gradient` takes each column's finite difference row by row, at the unchanged 1e-6 (DEC-406).** `central_difference()` sums (u - d)(u + d) over the rows; the five cases read green in GCC Release, Debug and portable and clang Release and Debug, every column within 5.9e-14 of S407's D(iii) and of the `__float128` reference. Before it, GCC Debug and portable read the factor case red, 6.54e-6 at 484, on the tree in force.
- **Nothing the test asserted is weaker.** The fast check planted 24 wrong gradients of its own, each read in GCC Release and GCC Debug: all red under the new form, two of them green under the old. Five `mean_ulps()` checks are new: each case's mean of squared residuals within 64 ulps of `error_range()`'s (read at most 1), so the difference still answers for the function the tuner minimises.
- **What the gate does not see yet:** a revert to the old double sums is read red in GCC Debug and portable only, not in GCC Release, the gated configuration; S430's Debug entry for this test is what will hold it. On S126's landing S407 read it red everywhere, and the landing reads that again.
- **Coordinator's rulings, none a recorded decision:** `MEAN_ULPS` is 64, a margin over the 1 read; the pair programs (`S124_factor_gradient_rows.cpp`, and S126's when it lands) keep the difference that picked their pairs, as the record that re-derives them (DEC-142); `adocs/data/S407_probe.cpp` asserts the old form bit for bit and fails if rebuilt on this tree, which no gate, test or target does: it stays as S407's record. The Mac's reading of the five cases is S403's item (14); item (13) is S420's and lands with it.
- **In progress:** S126's landing, on this commit, by route 4 (the one pair for 1132, the flat clause scoped, `CLAMP_PUSH` re-derived; S407 expects +80). S423 in its second review round. S420 waits for the machine. **Next free step id: S440 (S440 to S450 reserved for S423's files). Next free decision id: DEC-422.**

## 2026-12-10 21:38: S419 closed: the documents' and the data's clean-up has its inventory and eight steps (S432 to S439)

- **S419 is closed (this commit): the clean-up of the documents and the data has its inventory and its plan.** `adocs/data/S419_inventory.md` at `2f87467`, every count by four scripts beside it: `DEV_MANUAL.md` 10054 lines, `status.md` 2653, 416 decisions and no index; 1292 tracked data files, 257.7 MB, 7 named by nothing; `.tuning/` 49.52 GB, of which 277 entries (4.39 GB) are archived whole and still on disk. The seven false statements of the analysis are still false.
- **Eight steps are filed (DEC-409), all before S391:** S432 `status.md` as a view, S433 the false statements and a check of the manuals' statements, S434 the rules that keep the documents small, S438 a generated register of decisions and step ids, S439 the disk, S435 `DEV_MANUAL.md` rewritten, S437 the rule files in one diff the owner sees first, S436 `specs.md`, `MANUAL.md` and `TOOLCHAIN.md` without history.
- **The fast check took four rounds and changed S439.** As first written it could have removed units outside the 277 the owner ruled on, and scratch whose binaries no archive held. It now removes, of the 277, only what a fresh `--verify` passes directly before; keeps DEC-414's units out by rule; and removes a closed step's scratch only when the entry on disk, its manifest and a whole archive in the owner's folder agree file by file. The data classes were wrong for 243 files (markdown emphasis read as a glob) and are corrected.
- **Coordinator's rulings, none a recorded decision:** S436 rests on the owner's request and on the rule that `specs.md` holds current state, and is ordinary plan work; S437 shows the owner two groups of hunks, those a decision rules and those none does (a Linux check beside POWER, the manual-paragraph rule), the second landing only on a yes that names each; DEC-405's "`AGENTS.md` is not changed" stands.
- **Nothing is open to the owner now.** S419's reading of every question in this file against the decisions: S267's and S152's order and mop-up's shipping are overtaken by events; the trainer, its dependency and the generation's node budget are phase two's; money or hardware for measurement is asked once, at S389's pre-registration; three later asks wait on their triggers (the drift pin, the bishop-and-knight term with S431, S127's phase). His own to-dos are unchanged: the Mac's session for S403, `commit.cleanup` there, S413's instructions, the `README.md` clone URL.
- **In progress:** S422 (handed back, in its fast check), S423 (in its test gate), S420 (waiting for the machine for its mutant table). **Next:** S126's landing on S422. **Next free step id: S440, and S440 to S450 are reserved for the eleven steps S423 files. Next free decision id: DEC-422.**

## 2026-12-10 21:10, on the MacBook: S403's readings taken; the probe is green on bash 3.2, the Mac's gate is red on nine counts that are not the gate's; nothing committed

- **S403 is in `plan_current/`, not closed, and nothing of it is committed.** One Opus 5.5 subagent took every reading of items (1), (2), (6) to (12) on the MacBook at `c1f26a2` (bash 3.2.57, Apple git 2.54.0, Xcode's python3 3.9.6, clang-format 23.1.7), recorded and fixed nothing. The record is thirteen `adocs/data/S403_*` files and two sections appended to the step file: the pre-registration of (3), written before (2a) to (2c) ran, and the readings. `git fetch` fails on the Mac in this session (no key), so `c1f26a2` is the tree as pulled.
- **(2a), (2b), (2c): none seen.** The interactive shell keeps the terminal after each probe, the probed `sh` has a group of its own, the deadline's kill and the exit trap's kill on INT, TERM and HUP reach the stub and its child by PID, and no `Killed: 9` prints. By the pre-registration no change to `tools/gate.sh`. Every part that drives `probe_of` and the exit trap is green.
- **The Mac cannot pass the TESTS gate today: 10 of 103 fast tests fail in both builds, the same ten in three suite runs, and `./clang-format.sh --check` fails.** In each the gate's own answer was right; the causes are the tests and tools on macOS. R1 `test_gate_strays` case 67 (Xcode's python3 writes bytecode under `~/Library/Caches`, so no `__pycache__/` is left); R2 the four `names` parts (BSD grep refuses a `-F -f` line over 65536 bytes); R3 `test_fastchess_script` `BARE_FEN=1` (BSD `wc -l` pads its count); R4 the same test takes 85 to 89 s against 60, about 19 s of it GPG signing of 88 sandbox commits (S420's subject) and 65.9 s without; R5 `test_tuner_box` (`mapfile`); R6 `test_s358_archive_table` (APFS directories have `st_blocks` 0); R7 `test_s152_void_anchor` (GNU `sed -i`, `/proc/stat`); R8 `test_s380_causes` (`statistics.correlation`, Python 3.10); R9 the format check on `src/data_structures.hpp:639-641` with clang-format 23.1.7; R10 `test_gate_probe` red once in six suite runs, green in eleven direct runs, cause not established. R1 to R3 were shown green by the smallest edit in a throwaway clone (`adocs/data/S403_diagnosis.txt`); nothing in the tree was edited.
- **Also read:** `trap -p INT HUP` prints nothing on bash 3.2 for a signal ignored at the shell's entry, so the preconditions of cases 64 and 72 are silent there, as (7d) allows, and `DEV_MANUAL.md`'s advice to check a shell that way holds on bash 5.2 only. `git -c core.fsync=none` does not warn. The fresh-clone reading of `__pycache__/` in (11) was not taken; the main checkout's is the closest and shows none. The Mac's git config has no `commit.cleanup` (the 2026-12-04 note's open point) and has `commit.gpgsign true`; every sandbox commit of the fast tests is signed there, about 0.19 s each.
- **Done on the Mac besides:** `git submodule sync`, as the 2026-12-06 23:31 section says; the doctest URL in the clone's config is the https one, the checkout unchanged at `ae7a135`.
- **Put to the owner, blocking the step:** (1) how the record is committed, since no gated commit is possible on the Mac while R1 to R9 stand; (2) whether the reds are fixed now and in what unit; R4 and R9 each need a decision of their own. No step id and no decision id was allocated on the Mac: the workstation may allocate S422 and DEC-406 meanwhile.
- **Owed after that:** accept (5)'s gate on the workstation, which the Mac cannot give; the fast check over the step's diff, at its completion.

## 2026-12-10 19:16: the owner answers every open question (DEC-406 to DEC-421); S422 to S431 filed; S421, S030 and S129 retired; S420 in progress

- **The owner answered every question that was open, on 2026-12-10 before a shutdown, one dialog at a time, each with the coordinator's recommendation beside it.** Sixteen decisions record them, DEC-406 to DEC-421, the first in the short form he ruled the same evening (heading, Tags, Decision, a one-line Why). He pushed `dd73741`, `0bb210f` and `c1f26a2`.
- **S126 is unblocked (DEC-406).** Route 4: S422 first (`test_tuner_gradient` forms its differences row by row, closing on the workstation), then the landing with the one pair for parameter 1132 and S124's and S102's flat clause scoped to their own families. Behind it S374's points, S351 and the `src/` fillers.
- **The code refactor is a go (DEC-408):** every proposed step, the result shown to him after the eighth, his 2025 lines the direction and not the ceiling, the cleanly moving test-only code out to a support library, one types header, the style rule in `AGENTS.md`. S423 is its step 0 and files the rest.
- **Documents and data (DEC-409):** `status.md` a view, `DEV_MANUAL.md` rewritten without history, `AGENTS.md` and `CLAUDE.md` trimmed on a diff he sees before the commit, a generated register of decisions, done steps and tracked data left in place; on the disk the 277 entries archived whole removed after a fresh verification, the unused books and August builds removed, closed steps' scratch archived and then removed. S419 closes with its inventory and files those steps.
- **Provenance (DEC-411 to DEC-413):** `UCI.txt` out (in S386), the book and the CCRL rows stay, the leaked-prompt passages are removed (S428, not the paraphrase the coordinator recommended), rampart's fixtures become upstream's MIT files (S427), doctest, nlohmann and splitmix64's constants admitted, moltke his and MIT, `LICENSE` to read 2025-2026 at S390; reading another engine's source for a fact is admitted, never to implement (his choice over the coordinator's "closed unless he says so"); the uncompared `bitboard` lines are compared by a clean auditor at the release candidate (S429); `phase_value` is derived from the fitted material values and decided by SPRT after S126 (S426), its fit carried to phase three.
- **Ended or retired:** the gate-test series on the `adocs/` flag rule (DEC-410: S421 retired, what the test leaves listed in `DEV_MANUAL.md`); S030 and S129 (DEC-417: phase three's tables come from the engine's own retrograde generator, S431); no new SPRT stopping rule (DEC-418).
- **Also ruled:** S389 plays the sixteen anchors (DEC-415); S406's readings final and the two tree units archived (DEC-414, S424 and S425); `AGENTS.md`'s DATA wording and `--no-tests=error`, and the weekly Debug list by a label (DEC-416, S430); DEC-398 to DEC-404 ratified and two test patterns recorded (DEC-419 to DEC-421); outside coding the coordinator picks an agent's model and effort, reviewers staying at xhigh (DEC-407).
- **Still his, none blocking:** the Mac's session for S403, `git config commit.cleanup` unset there, S413's per-machine instructions and the root `README.md`'s clone URL; the diff of the rule files when S419's step has it; the checkpoint after the refactor's eighth step. The I/O pressure of 2026-12-07 to 12-09 has no cause found; he suspects a package upgrade.
- **In progress:** S420, resumed after the restart by a fresh implementer from its progress file (parts A and B done before the shutdown). **Next:** S422, then S126's landing; S423 and S419's close beside them, neither holding the machine. **Next free step id: S432. Next free decision id: DEC-422.**

## 2026-12-10 16:12: S417 closed: the gate test holds each adocs/ flag class by every name the tree holds

- **S417 is closed** (this commit), in three rounds. Case 74 of the gate test plants every tracked name the checkout holds in each class of the `adocs/` flag rule (1028 today), read from the index at run time, the classes in the test's own words, and the gate must refuse naming each, in each mode with each flag: four new parts, `names` to `names4`, 103 fast entries per build. The 13 cuts S415's check left alive are red on them and green on `0bb210f`; the shipped gate is green; `tools/gate.sh` is unchanged.
- **The fast check, three rounds.** Round one, "not fit": two rows held each file in two of the four (mode, flag) pairs, and three cuts leaving one real file unasked in one pair passed every part; now one row per pair, and one-file cuts in all four pairs are red (G302 to G306 in the table, and two more of the reviewer's own). Round two, "not fit" on documents only: the loaded timing had been launched at nice 10, so its numbers were low, and three sentences said more than the runs; the 21 parts were re-timed with the loops read at nice 0. Round three: fit, with three notes on sentences fixed after it and read by the coordinator as a diff of sentences only; the commit gate is the suite's reading on the final tree.
- **What the rows do not hold**, in `DEV_MANUAL.md`: a cut that still asks every name the tree holds today, as a list, a pattern or a bound (three shown passing); a cut telling planted bytes from the tree's; a class the tree empties, held by S415's two planted names only. Accept (3) as filed called a list "the only kind left", which did not hold; the step closes in the wider form by the coordinator's ruling, the accept's text left as filed and the stamp saying so.
- **Parts under load**: 21 parts, three runs each at nice 10, near idle and beside 12 busy loops read at nice 0, all inside 60 s; the thinnest is `stamps` (S415's part) at 42.6 s, the four `names` parts at most 34.3 s. No `TIMEOUT` moved. Each gate now runs about two minutes longer per build.
- **Mutants**: 406 of 406 killed by an assertion, no crash, no timeout, the table re-run whole on round two's tree (155 min at four jobs); the final tree differs from the table's in six paths, the script in its docstring only and `tests/CMakeLists.txt` in comment lines only.
- **Filed with this commit, both found by S417's fast checks and older than it:** S420, a fast test that commits in a sandbox still reads its caller's global and system git configuration; S421, a gate that passes over a file under `adocs/` carrying both flags, or over a flagged file absent under `adocs/data/`, passes every part. Both fillers (DEC-171). S403 gains item (12): the four `names` parts on bash 3.2.
- **Put to the owner, not blocking:** S421 is the fourth step in a row on this one rule's test, each found by the fast check of the one before, each costing a mutant table of about two and a half hours. A decision stating in `DEV_MANUAL.md` what the gate test holds and what it leaves would close S421 without rows and end the series; without it S421 stays a filler in the queue. The coordinator recommends the decision: the shipped rule is right in every finding so far, and only the test's reach is in question.
- **Next:** nothing but fillers is unblocked without the owner. S126's landing, S351 and what follows wait for his two answers of the 2026-12-06 17:47 section; the code refactor waits for his go and six choices, S419 for seven. **Next free step id: S422. Next free decision id: DEC-406.**

## 2026-12-10 04:39: S357 closed: datagen reads the position a game stops on at the ply cap

- **S357 is closed** (this commit), in two rounds. `tools/datagen` scored a game stopped by `--max-plies` 0.5 without reading the position its last move reached; a mate there is now the mating side's point. The game loop is `play_game()` in `tools/datagen_rules.hpp`, the search passed in, and `tests/test_datagen.cpp` drives the loop itself. The mate case was red on `dd73741` with the loop moved and the fix left out. Fixed-seed runs with no game at the cap, and with all 48 games capped at 30 plies, are byte-identical to `dd73741`. No `src/` change; no Debug self-play owed, since `make_move`, the generator and the search are untouched.
- **What the corpora show** (`adocs/data/S357_count.py` and its reading): the games that ran the full cap, each scored 0.5, are 397 of S122's 150000, 26 of its sample's 12000, 48 and 27 of S126's two samples' 12000, and 5 of S331's 2400. That is an upper bound on the affected: no row is marked as the position a game stopped on. S126's preparation already drops S122's 397 (DEC-373), so the refit does not move.
- **The fast check, two rounds.** Round one read the code fit and blocked on two sentences wider than the runs: that no run writes the stop position, where `qs` and `pv` rows can name it, and the count's "every recorded run". By the coordinator's ruling the implementer also dropped a redundant guard, shown equivalent at every exit of the loop with the runs byte-identical again, and added a case holding that the repetition count is not told of the stop position. Round two read fit; the reviewer's own TESTS run was 99 of 99 in both builds. Left as stated, not blocking: `S357_count.txt` lists its commits and sha256s without the sentence joining each log to its commit, and its 107 other runs count fifteen of the review's own scratch runs, as the file says.
- **Order, by the coordinator:** S357 was taken before S417, being a defect in the tool that makes phase two's first corpus. S417 starts next, as filed. Put to the owner beside it, not blocking: S417 is the third level of the gate test's hardening, its own file says one kind of cut survives it, and it costs a two-hour mutant table and, on S415's and S416's record, a day of rounds; he may close it instead by a decision that states the bound in `DEV_MANUAL.md`, which leaves the thirteen cuts S415's fast check found alive and named.
- **The refactor analysis's compiler readings are taken** (the 01:57 section said they were being taken): the 33 struct sizes are confirmed, a comment-only edit leaves the object code byte-identical, the dormant evaluation terms have no code in the release path, and test- and tool-only code is 45.6 KB of the shipped binary. The untracked plan carries them. Still awaited from the owner: his go and six choices on the code, his seven on documents and data, and his word on the reviewers' effort.
- **Next:** S417. S126's landing, S351 and what follows them still wait for the owner's two answers of the 2026-12-06 17:47 section. **Next free step id: S420. Next free decision id: DEC-406.**

## 2026-12-10 01:57: S418 closed, the fast suite no longer follows its caller's TMPDIR spelling, git variables or bytecode; S419 filed; the owner's requests of the night

- **S418 is closed** (this commit), in two rounds. The fast suite gives the same verdicts in three respects its caller's environment used to reach. `TMPDIR` spelling: case 30 of `tests/test_fastchess_script.sh` and cases 40, 43 and 60 of `tests/test_gate_script.sh` expect a path in the program's own spelling, derived apart from the program, each still a whole-path comparison; shown for `TMPDIR` spelled plainly, through a link, with a trailing and with a doubled slash (the whole suite, 99 of 99 each where the starting tree read 99, 98, 96 and 96) and with `.`, `..` and two leading slashes (the three tests); a `..` after a symbolic link is not supported, as a relative `TMPDIR` is not. Exported git variables: every fast test that runs git, but one that builds git's whole environment itself, clears what `git rev-parse --local-env-vars` lists before its first git command; the whole suite under `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` at a scratch repository reads 99 of 99 with that repository unchanged, where the starting tree wrote dozens of commits and worktrees into it. Bytecode: `-B` on every `python3` registration but two, `sys.dont_write_bytecode` in five scripts under `adocs/data/`, so a first run in a fresh clone leaves no `__pycache__/` in either build. `fastchess.sh`, `rating.sh`, `tools/gate.sh` and `src/` are not edited: no A/A owed (DEC-143), 99 fast tests in each build as before.
- **The fast check, two rounds.** Round one read "not fit" on two things. The edit to `adocs/data/S380_causes.py` moved the bytes S385's provenance script pins in row R101, and that script, which is not in ctest, refused the tree; and seven sentences said more than the runs showed, among them that `lexical_path` handles every `..` (after a link pointing elsewhere bash falls back to the physical path and the three cases are red, on the starting tree as well). Accepts (1) to (4) held on what the reviewer re-ran, and no assertion got weaker by its cuts. Round two re-pinned R101 as S413 did, the file read again and its two added blocks holding no rating, and cut the sentences to the runs. Round two read fit: the delta is four paths, only comment lines changed in the gate test, the provenance script exits 0 on the tree, and the reviewer ran the `..`-after-a-link spelling on the starting tree itself, red there too. One nit stays: the Done line counts six `adocs/data/` scripts and names the moved pin, not `S385_provenance.py` as a seventh edited file. The reviewer's two slips of round one, with no effect found by its own readings: `write-tree --help` typed twice in real checkouts, where git prints help and writes nothing, and a mutant writer that took `--help` as its output directory inside the reviewer's own clone.
- **What the step costs, stated in its file.** Ten committed readings of S379 and S380 and `S380_ledger.tsv` record the sha256 of `S379_census.py` and `S379_oracle.py` as they were, and three that of `S379_classify.py`: re-deriving them needs the older blobs. `S380_causes.py`'s `check_header` refuses its own earlier outputs, as after S397. Nothing holds the git clear or the `-B`: a new test that runs git without the line, or a new `python3` line without the flag, brings the old behaviour back and no test notices.
- **By the coordinator's ruling:** S403 gains item (11), the fast suite run on the Mac three times (its own `TMPDIR`, one holding a doubled slash, the three git variables set at a scratch repository) and S418's shell and CMake forms checked on bash 3.2, none of which was run there.
- **Proposed to the owner, not blocking.** (1) A decision that tests clear git's repository variables while the programs keep honouring them. Why: a future test author would work it out again, and whether `fastchess.sh`, `rating.sh` and `tools/gate.sh` should clear them too is not settled by the code. (a) Record it for tests only, recommended: nothing changes in the programs; (b) the programs clear them too: a step editing three scripts, an A/A owed for `fastchess.sh`, and a gate started from a hook no longer follows the hook's repository; (c) unrecorded. (2) Whether anything should hold the `-B` and the git clear. (a) The rule with no guard, recommended as a judgment and not a measurement: a regression shows as `__pycache__/` in a later step's status, or as S416's hazard returning unseen; (b) a guard step, one fast test reading `tests/CMakeLists.txt` and the test files as text; (c) nothing.
- **The owner's rule on agents, 2026-12-10 (DEC-405):** coding and grunt-work agents run as Opus 5.5 at effort high. The fast-check reviewers stay at xhigh until he says otherwise; he was told and has not answered.
- **The owner asked for a refactor of the engine's code before phase one closes, analysis and plan first, his go after.** His words, 2026-12-10: "voglio aggiungere un ulteriore task perima di chiudere la fase 1. Voglio che venga fatta una analisi della codebase del engine (test sclusi, mi interessa solo il codice che va a finire nel engine) e si cerca di migliorare la struttura del codice con i seguenti obiettivi: tagliare via le parti morte o ridondanti; renderlo piu compatto; renderlo piu efficiente, come per esempio compattando le struct, rimuovendo branch o path non necessari, rimuovendo dati che non sono necessari o utili; renderlo piu omogeneo e lineare da leggere. Voglio anche avere delel regole: lo stile del codice deve rispettare quello mio originale; deve essere data oriented dove e' possibile in modo da evitare branching; evitare virtuosismi non necessari, keep it stupid, keep it simple; Ninete oggetti, interfacce e cose simili dove non necessario; la semplicita' e le performance sompra i virtuosismi e pattern e best practice; Ridurre i commenti e cercare di fare in modo che il codice sia semplice e auto esplicativo, commenti solo dove non e' immediatamente chiaro cosa succede. Fai una analisi e prepara un piano e fammi un riassunto. io devido poi se proseguire." And, the same night, on the points the coordinator raised: "Commenti -> sistemare insieme al codice; dati non utili possono rimanere, io mi rifersico al codice e commenti; aggiungi un nuovo step pre chiusura fase uno. Pulizia documenti e dati. Questo richiede una analisi separata e un piano separato; il costo di risistemare i test va bene per il la pulizia". Read as: the comment work parked by DEC-342 and carried by DEC-392 (3) is taken up again for `src/`, with the code; the zero-weight evaluation terms stay (DEC-392 (3) stands there); re-anchoring tests and mutants is an accepted cost. The decision that records this is written when he gives his go.
- **The code analysis, at `2fb871b`, five readers compiling nothing.** `src/` without the book is 22842 lines: 10758 code, 8918 comment (45 %), against 3898 and 565 (13 %) on his `bitboard` branch; agents wrote 8560 comment lines and 7941 code lines. About 6000 comment lines are removable under his rule (a sample of 42 blocks, 60 to 75 %). `negamax_at` is 1810 lines, 542 of them code. About 2100 lines of `src/` exist only for tests and tools, and `leaf_walk` (410) only for the data generator. 265 mutants anchor on exact source text, 182 on `search.cpp`. No change that alters play is proposed, and no speed gain is promised: each speed item found is probably under the machine's 2 % floor (DEC-266). The proposal is thirteen steps, from dead code and comments by module to structure, efficiency, a rule for agents and one non-regression SPRT, about 22800 lines to about 13500. The findings and the plan are under `.tuning/coord/refactor_analysis/` (`PLAN.md`, `style.md`, `board.md`, `search.md`, `eval.md`, `front.md`) and enter the tree with the step that records his go. The compiler's readings (layouts, what the engine binary does not use, coverage, an instruction profile) are being taken.
- **Put to the owner on the code, each with the coordinator's recommendation first.** How far: all thirteen steps with a checkpoint after the eighth; or without the restructuring and speed steps; or dead code and the search's comments only; or nothing. Style reference: his 2025 lines on `bitboard` (they match his comment rule); or the 2026 lines too. Test- and tool-only code in `src/`: move what moves cleanly (about 1060 lines) and leave the search's and the evaluation's test probes; or move and consolidate all (about 2500 lines, over 80 test call sites); or leave. `data_structures.hpp`: keep his one header; or move about 800 lines of search, table and evaluation types to their modules. His own dead debug helpers (about 60 lines): delete but `print_nice_board` and `print_move`; or keep. A code-style rule for agents in `AGENTS.md`; or in `DEV_MANUAL.md` only. Why each is his: the style is his own, the rule file is his, and the scope decides weeks of work.
- **S419 is filed** on his word: the clean-up of the documents and of the data, as its own analysis and plan. The analysis was read the same night by three readers. `adocs/status.md` is 2607 lines where the rule calls it a view, `DEV_MANUAL.md` 9813 (8 % commands), `adocs/decisions.md` 19759 and growing 345 lines a day in December with no index on top; 7 of 31 checked statements in the manuals and rule files are false today; about 25 questions for him are scattered over this file, one restated 21 times. `adocs/data/` is 258 MB and `.tuning/` 50 GB, 4.39 GB of it archived whole and still on disk. The growth comes from the closing routine itself: a status section per close that is never dropped, long decisions, manual paragraphs appended and not rewritten. Nine steps are proposed and seven choices put to him (this file as a view; the manual in a newcomer's order; the rule files; a generated register of decisions; done steps left alone; tracked data left in place; the disk). The findings and the plan are under `.tuning/coord/docs_data_analysis/`.
- **Next:** S417, then S357. S126's landing, S351 and what follows them still wait for the owner's two answers of the 2026-12-06 17:47 section. **Next free step id: S420. Next free decision id: DEC-406.**

## 2026-12-09 13:45: S416 closed, three test directories proved to lie outside every checkout before use; S418 filed from its fast checks

- **S416 is closed** (this commit), in five rounds. The three test directories that claimed to lie outside a git checkout and never checked it -- case 8's sandbox in `tests/test_fastchess_script.sh`, case 27's `git archive` extract, and the `Sandbox` root of `tests/test_mutation_check.py` -- are used under `GIT_CEILING_DIRECTORIES` at their parent (first, and as its physical path; an inherited list kept after it), and each case first asks git whether it finds a repository from there, failing by name. Case 8 exports the ceiling once, asks in the subshell the script then runs in, does not start `fastchess.sh` when git finds one, and afterwards reads how the run ended: `SPRT-RUN-FAILED: exited 128`, which the script prints when its first git call finds no repository. The question prevents what it can see; the last assertion detects, after the fact and with the worktree already registered, a run whose environment changed after the question; a run whose git dies with status 128 in what it found passes it, and the four such cases run wrote nothing there. Red first in a scratch clone with `TMPDIR` inside it: on the starting tree with the clone dirty, case 8 passed and left `.ref-builds/1015329` registered in the clone with an engine built there, which is S408's incident. An strace of every fast test under such a `TMPDIR` saw 15984 git processes on the starting tree, 45 of them climbing, all at the three sites, and none of 15959 climbing on round two's tree; rounds three to five added one assertion over a file's text, comments and words. The fast suite in the clone, `TMPDIR` inside and outside: 99 of 99 both, the same verdicts, the clone's worktree list and status unchanged. `fastchess.sh`, `rating.sh`, `tools/gate.sh` and `src/` are not edited: no A/A owed (DEC-143), 99 fast tests in each build as before.
- **The fast checks, one a round.** The first read round one not fit on words: the trace of git calls was called complete and had missed a test that empties its environment; three files were listed as holding a repository of their own and run no git from `TMPDIR`; "every run asks git about the list" where 28 of 62 launches are refused before asking; the stamp called green a run case 30 had failed; and case 30's cause was given as a link alone. It also found a gap in the code: case 8 gave its ceiling to the question and to the run apart, and a cut dropping only the run's left the case green with a worktree added. Round two answered with one shared export and an strace of every fast test in place of the wrapper's counts. The second check then showed five cuts that change the environment after the question, each green with the incident repeated, so "the two cannot differ" was false; by the coordinator's ruling round three added the assertion on the run's ending, which is red on all five. The third confirmed the code by run and found one false sentence about what the mutation tool runs before it refuses, and words wider than the assertion; round four corrected them and the failure message. The fourth, a narrow one, confirmed that round four changed comments, words and that message alone, and found one sentence of `DEV_MANUAL.md` wider than the code (a run whose git dies under the script's own `fail` does not pass the last assertion); round five corrected it and four imprecise sentences. Its confirmation over round five's delta read fit: the trees, comment-only changes in the two test files, each changed sentence true.
- **Coordinator's rulings, none a recorded decision:** the second check's finding was closed by an assertion and not by words alone, so a run that saw a repository is red by name even where the question before it could not see the change; cases 27 and the mutation row were not restructured, a later assertion of each being red on the same cut (run by the implementer and by the second check). Briefs keep exporting `GIT_CEILING_DIRECTORIES` beside `TMPDIR` after this step: one line a brief, and it covers a directory without `.git` that no step has proved yet. A weekly traced run of the suite in `tools/gate_extra.sh`, proposed by the implementer, is not filed: a traced suite run of about a quarter of an hour and two clones a week against a reach the briefs' line already covers; it stays open to the owner.
- **Proposed to the owner, not blocking: a decision recording the pattern for new tests.** Why: a test directory without `.git` needs four things together -- the ceiling at its parent, given first or as the physical path, an inherited list kept, the question asked under the environment the run gets, and the run's own ending read -- and this step needed five rounds to get them and to say them truly. (a) A short DEC naming them, with case 8 as the reference: one entry, and the next such test is briefed from it. (b) Nothing: `DEV_MANUAL.md`'s two paragraphs say it at the sites, and a later test may take half, as `test_build_info_freshness.sh` took the ceiling and drops an inherited one. Recommended: (a).
- **Filed: S418**, before S417. A `TMPDIR` not spelled canonically turns three fast tests red, on the tree before this step as after it: case 30 of `test_fastchess_script` through a link, a trailing slash or a doubled one; `test_gate_refs` (cases 40 and 43) and `test_gate_probe` (case 60) with a trailing or a doubled slash. Case 30 compares the sandbox's path as `mktemp` spelled it with the physical path `fastchess.sh` prints; the two gate tests' cause is not traced. Not run on macOS, whose logs in `adocs/data/` print temporary paths under `/private/var/folders/`. **For the owner's eye, as the rule on a test that looks wrong asks:** case 30 looks wrong, not the script; S418 changes what it compares with, never how strictly, and stops and comes back if a cause lies in `fastchess.sh`, `rating.sh` or `tools/gate.sh`. The same step takes the other two findings: an exported `GIT_DIR` made `test_fastchess_script.sh` write 84 worktrees and 88 commits into the scratch repository it named (a hook, `git bisect run` and `git rebase --exec` run their command with some of those variables exported, as `tests/test_build_info_freshness.sh` has said since S228), and a first suite run in a fresh clone writes `__pycache__/` into `tools/` and `adocs/data/`.
- **Three incidents, none with an effect found.** The first reviewer's cuts emptied a ceiling with `TMPDIR` outside its scratch clone, so about thirty read-only git commands (`rev-parse`, `status --porcelain`) ran in the main checkout without `GIT_OPTIONAL_LOCKS=0`: the index's time stamp, the worktree list and the status were unchanged. The implementer's round two started a second gate while its first was still running, a TERM having reached the wrong process group; both ran on the same build directories for eleven minutes, and only a third launch, alone, was reported. The third reviewer typed `git write-tree` in the step's worktree, which the harness refused before it ran. Later briefs carry the lessons.
- **S403** (the Mac, bash 3.2) gains item (10) by its fifth amendment: both files run there under the Mac's own `TMPDIR`. **Next for an implementer:** S418, then S417 and S357. S126's landing and S351 are still held behind the owner's two questions of the 2026-12-06 17:47 section.

## 2026-12-09 04:45: S415 closed, each class of the `adocs/` flag rule held by two names and no gate test part past its limit under load; S417 filed from its fast check

- **S415 is closed** (this commit), in three rounds. Case 74 flags and edits a second file in each of the ten glob classes of S408's rule, named outside any narrowing to the first, refused by ref and under `--message`; the three cuts S408's fast check left alive and seven of the step's own are red on the new rows. `base` is now `base`, `sizes`, `numbers`, `refs` and `standing` is `standing`, `stamps`, `table`, `overrides`: seventeen parts, 99 fast tests in each build, every case's text and order unchanged, no `TIMEOUT` moved. At nice 10 beside twelve nice-0 busy loops the slowest part, `stamps`, reads 39 to 41 s of its 60 (S408's `base` 105 to 107 s, `standing` 123 to 126 s). The mutant set is `adocs/data/S415_script_mutants.py`: 386 of 386 killed, each by an assertion, each registered part run alone as `ctest` runs it, 124 minutes at four jobs. `tools/gate.sh` is unchanged.
- **The fast checks:** the first found round one not fit: nothing tied the copies of cases 45's and 46's commands, which three of the new parts run, to the cases (six edits to either case left every part green), and the mutant script told a crash and a timeout apart for 338 of its 386 rows only. Round two added a guard that compares the copies with the cases' own lines, read from the test file, and gave the script its own runner for every row. The second check, cut short by the shutdown of 2026-12-07, found that guard dropping gate runs from the copies as well, so a gate run added to a copy passed; round three made a copy that names the gate's runner red. The third check found the diff fit: 67 cuts of its own, each run in the five parts of the sixth sandbox, came out as the words say; a 44-row sample of the table, run against the final tree, has the table's columns; the four parts' loaded times are within 2 s of the shipped figures, its slowest run 41.6 s. The table ran whole three times and no row moved. `DEV_MANUAL.md` states what the guard does not hold: a command on a case's `status=` line or in the `if` that checks it, what the compared lines call, and the guard itself, which nothing holds.
- **Coordinator's rulings, none a recorded decision:** the three parts that rebuild V2 and C1 keep their copies of cases 45's and 46's commands, held by the text guard (a helper both would call means editing the two cases, which the step excluded); a mutant table runs each registered part alone from here on; a kill is an assertion or, counted apart, a crash, and a timeout never is. **A note for the owner, not blocking:** the step's accept asks each part to end inside its limit under that load, which holds with 18.6 s to spare; S405 and S408 had aimed at half the limit when they split their parts, no rule records that aim, and holding it would mean splitting case 44 itself in a step of its own.
- **Filed: S417.** Thirteen cuts that write a class as both of case 74's planted names, or as one pattern covering exactly those two, still pass the `adocs` part; six pass the whole gate test, and between them leave unasked `S122_goldens.txt`, `S124_aa_20261112.txt`, `S240_rating_report.txt` and `ledger_seed.tsv`, which the suite reads. The shipped rule is right. The rows are to take their names from the tree itself.
- **The machine, cause not found:** `/proc/pressure/io` read 53 to 96 % from 2026-12-07 to 2026-12-09, across a restart, with the machine near idle and no disk traffic to speak of; a synchronous write is healthy and the one visible writer was `jbd2/dm-1-8`. Near-idle times of the gate test read about a third longer than at 06:00. An A/A precedes any rated run in any case; the owner may want to read `dmesg`.
- **S403** (the Mac, bash 3.2) gains the new parts and the guard by its fourth amendment. **Next for an implementer:** S416, then S417 and S357. S126's landing and S351 are still held behind the owner's two questions of the 2026-12-06 17:47 section.

## 2026-12-07 06:34: S408 closed, the gate asks flags under `adocs/` and no data script imports before the standard library; S415 and S416 filed from its fast check

- **S408 is closed** (this commit), in one round: its fast check found the diff fit, after tracing the 93 fast tests itself, attacking the rule (every attack refused by the new gate, passed by the old), re-running 81 of the 376 mutant rows against the shipped tree with the same columns, and making 27 cuts of its own. `tools/gate.sh` refuses, in both modes and before the suite, an assume-unchanged or skip-worktree flag on a file of the classes the suite reads under `adocs/` (the documents directly under it, the step files in `plan_todo/` and `plan_current/`, and under `adocs/data/` the scripts, the `.tsv`, `.txt`, `.pgn`, `.json` and `.cpp` files and `S219_aa_calibration.log`); untracked files there are still not asked, by S404's ruling. Cases 41 and 68 are byte for byte. The two pairs tests run `python3 -I`, five scripts append their directory, `S331_measure.sh` and `S380_stage.sh` follow, and `tests/test_adocs_import_order.py` holds them. S405's five leftovers are closed: three of the four cuts are killed, case 73's bound is stated where whole seconds cannot kill the fourth, and a gate stopped with its stderr closed dies of the signal again. The gate test is eleven parts, 93 fast tests in each build; the mutant set is `adocs/data/S408_script_mutants.py`, 376 of 376 killed in 104 minutes.
- **Two readings of the table the stamp states and the check judged sound:** its header's count of S405's rows was re-rendered after the run (the script had read 320 of the 344, the 24 skipped were checked red offline, and the check re-ran all 24), and the tree the table ran on cannot be rebuilt, differing from the shipped one by one comment line. S415's accept (3) keeps the staged diff with the run so the next table's tree can be.
- **Filed: S415.** The check's one finding (F1): case 74 holds each class by one file, so a gate whose class is narrowed to that file passes every test; three such cuts survive, and the coordinator saw two of them pass the `adocs` part. The shipped rule is right, the gap is the test's, and its fix owes the mutant table's gate rows again; it is carried, as DEC-404 (5) carried S405's, into the step that also splits `base` and `standing`, which the implementer measured at 102 to 105 s and 125 to 129 s of their 60 s at nice 10 beside twelve busy loops at nice 0, on S408's parent too (not reproduced by the check).
- **Filed: S416.** A suite run with `TMPDIR` inside a checkout made `test_fastchess_script`'s case 8, "a run outside a git checkout", add a worktree under that checkout's `.ref-builds/`: the sandbox never proves it is outside one. It happened in S408's own worktree and goes with it at the step's clean-up. **Until S416 closes, a brief that puts `TMPDIR` under `.tuning/` sets `GIT_CEILING_DIRECTORIES` beside it.**
- **S403** (the Mac, bash 3.2) gains the new parts by its third amendment. **Next for an implementer:** S415, then S416 and S357. S126's landing and S351 are still held behind the owner's two questions of the 2026-12-06 17:47 section.

## 2026-12-07 00:01: S414 closed, the data index is whole; the three steps S385 filed outside `src/` are done

- **S414 is closed** (this commit), in two rounds after one fast check that read all 89 rows of the first round against their files and step files (88 held, one clause re-worded); the second round's delta was read by the coordinator. The step's own worktree ran what needs no compile; the coordinator's gate on the commit ran both builds and the format check. `adocs/data/S414_index_check.py` (stdlib, reads a commit or the index, never the working tree) found 98 unnamed files on `15a29c9`, the same 98 on `7f54092`. S385's 106 are those 98 and 8 files the README names only by a `_suffix` abbreviation (`S087_rated1.pgn`, `_h2h.txt`, `_report.txt` and the like). Read literally, the same tables give S385's 107 with `README.md`. 90 rows were added, only added lines: after the step's last row for S024, S109, S145, S234 and S261, otherwise at the end in step order. Two more added lines put `| file | what it is |` and `|---|---|` over the block that starts at the `S230_r01_sweep.tsv` row: it followed a blank line with no header, so about 200 rows rendered as a paragraph. It was the only such block. One added line under the S276 bullet on `S206_truncation_drift.sh` says it now has a row. The check exits 1 on an unnamed file or a name matching no file. On the staged tree it reads 0 of each, exit 0. `adocs/data/S414_rows.tsv` holds each row's sources. `S385_provenance.py` on a scratch commit: every path covered, exit 0. `plan_prose_check` in all five modes and `test_plan_citations` are green. The check is not registered in the suite (the step's excludes). Builds, suite and format check not run: the coordinator's gate.
- **Of S385's findings**, F6, F7 and F13 are closed by S412, S413 and S414. F16 and F17 wait in S411 behind S126's landing, F14 in S386, and the rest on the owner's seven questions and five proposed decisions (the 22:08 section). S385's own count for F13, 106, reads 98 by S414's check: eight files are named in the index by a `_suffix` shorthand.
- **Next for an implementer:** S408 (the gate's reading of `adocs/`, with the five items S405's check left), which owes a mutant table run of about an hour and a half. S126's landing and S351 are still held behind the owner's two questions of the 17:47 section.

## 2026-12-06 23:46: S405 closed (DEC-404); S408 amended with what its check left; S414 in its second round

- **S405 is closed** (this commit): the gate's small remainders after S400 and S404. A `Log |` path git holds as a symbolic link is refused in both modes; INT, TERM and HUP print `GATE-FAILED: stopped by SIG<name>, exit <128+n>` and the gate re-raises the signal; case 64 kills S400's G128 at any load; case 73 holds the probe's clock; the `tree` part is split into `tree`, `probe` and `stops`, 87 fast tests per build; a new fast test, `test_src_starts_no_process`, holds the premise that `src/` starts no process. 344 of 344 mutants killed (`adocs/data/S405_script_mutants.txt`), after the implementer found its first two tables void: their tests started with SIGINT or SIGHUP ignored, which bash cannot trap. The implementer's own TESTS and gate were green on its worktree at 22:13; after that only text changed, and the coordinator's gate ran both builds on the final tree.
- **The fast check read it fit**, re-running the 24 rows of S405's own cuts and fifteen cuts of its own. Four of those survive today's tests and the second round found that a gate stopped by a signal with its stderr closed exits 1 where it died of the signal before S405. **All five are in S408's step file now** (items S405-a to S405-e), where the next mutant table run is. Until S408 lands, nothing here runs a gate with stderr closed.
- **DEC-404**, by the coordinator, shown to the owner: the gate does not follow a probed binary's children; `stty tostop` is documented, not handled; a signal to the gate's PID alone waits for the running suite command, to its group it acts at once; a signal ignored when the gate started stays ignored and the gate prints no note about it, so **a detached gate is stopped by TERM to its group**; the five leftovers go to S408.
- **S403** (the Mac's session) gains item (7): the `probe` and `stops` parts and S405's traps on bash 3.2, with the preconditions of cases 64 and 72.
- **S414** (the data index) is in its second round: its fast check read all 89 new rows against their sources and asks for a table header two hundred rows lack. S126's landing and S351 are still held behind the owner's two questions of the 17:47 section; S385's seven questions and five proposed decisions are in the 22:08 section.

## 2026-12-06 23:31: S413 closed, `.gitmodules` names doctest's https URL; what each of the owner's machines does; S405 next to close; S414 in its fast check

- **S413 is closed** (this commit), in two rounds after one fast check that reproduced every experiment; the second round's delta, wording only, was read by the coordinator. The step's own worktree ran what needs no compile; the coordinator's gate on the commit ran both builds and the format check. `.gitmodules` names doctest's public https URL in place of the SSH one, so a clone of the released tree no longer needs a GitHub key to reach the test framework. The gitlink stays `ae7a135` (v2.4.11); the new URL lists it, keyless, as its tag's commit; no fetch over https was run. `DEV_MANUAL.md` says what an existing clone runs to follow the change. The mutation check's prose, in `DEV_MANUAL.md` and `tools/mutation_check.py`, now asks for an ssh key only on a clone still holding the old SSH URL. S385's R005 names the new URL; its `.tsv` is not re-written (the coordinator's amendment). Round two, after the fast check, corrected wording only. The builds, both fast suites and the format check are the coordinator's gate and were not run by the step. **Still open, the owner's:** `README.md` clones the project itself by an SSH URL, which a stranger without a key cannot use; only the owner writes there. F7's other half, admitting doctest by decision, is S385's proposed D-a; whoever closes S385 records F7's URL half as closed by S413.
- **On the workstation the owner does nothing, and does not run `git submodule sync` there.** Its main clone holds S254's local path for the submodule; sync would replace it with the https URL, and the mutation recipe's submodule line would then go to GitHub on every new worktree. The build and the suite are unaffected.
- **On the Mac, after the pull**, from the clone's top level: `git submodule status tests/doctest` first. (1) A line starting with a space or `+`: the submodule is checked out and nothing is needed to keep building; to follow the change run `git submodule sync` if `git config --get submodule.tests/doctest.url` prints the old `git@github.com:doctest/doctest.git`, and leave it alone if it prints a local path. (2) A line starting with `-`: it is not checked out; run no `git -C tests/doctest …` command in that state, because git then answers for the project itself. If `git config --get submodule.tests/doctest.url` prints nothing, run `git submodule update --init`; if it prints the old SSH URL, `git submodule sync` and then `git submodule update --init`; if it prints a local path, `git -c protocol.file.allow=always submodule update --init tests/doctest`. Doing nothing on the Mac keeps the SSH URL, which works as long as its key does.
- **For the owner, found by S413 and not touched:** the root `README.md` clones the project itself by an SSH URL (its line 23), which a reader without a GitHub key cannot use. The file is the owner's.
- **S405** closes next (fit by its fast check, its text round read). **S414** (the data index) is in its fast check. S126's landing and S351 are still held behind the owner's two questions of the 17:47 section.

## 2026-12-06 23:16: S412 closed; S405 read fit by its fast check, a text round in flight; S413 in its second round; S414 in progress

- **S412 is closed** (this commit), in two rounds after one fast check; the second round's delta was read by the coordinator, the forum page's quotations re-checked against the saved copy. The step's own worktree ran what needs no compile; the coordinator's gate on the commit ran both builds and the format check. `tests/assets/perft_json/README.md` states where the three perft fixtures' positions and counts come from, as read on 2026-12-06 (the wiki's Perft Results page, CC BY-SA 3.0 by its footer; TalkChess post 508921, no terms stated, and the forum's terms page, silent on copyright in posts), and which numbers were recounted here. This closes S385's F6. What the reading found that S385's text does not say: the 2026-08-14 Stockfish run covered 56 of the 63 node counts at depth 1 or deeper, not all of them (seven above `depth_limit`, two at depth 9, outside its "depths 1 to 8"; which 56 is inferred); S205 recounted 23 layers of `perft.json` with python-chess; 7 of the TalkChess file's 14 comments are the post's headings, and the origin of the other 7 is not recorded. `adocs/data/S385_provenance.py` has R127 for the README (pinned) and R009 to R011 re-worded to match it, no other id or pin moved; the `.tsv` stays the reading at `7f54092`, so S385's accept (6) re-run reads R127 and the re-worded rows through `--since 7f54092`. The three pages read are kept, with sha256 and fetch times, in `.tuning/coord/S412/dl/`.
- **Nothing is asked of the owner by S412.** The README states what each source says of its terms and judges none; whether those terms are adequate stays the owner's, with S385's questions in the section below. The forum's terms page has one sentence a reader may take as covering posts ("any information you have entered … will not be disclosed to any third party without your consent"); the README quotes it and draws nothing from it.
- **S411's step file is amended**: its accept (5) no longer asks for the provenance table re-written, which cannot hold (the table names the commit it was read at); S412 and S413 were ruled the same way in their briefs.
- **S405**: its fast check reads it fit to commit, with five low findings. Four are cuts of the check's own that survive today's tests; they go into S408's step file at S405's close, where the next mutant table run is. The fifth is a manual sentence that says more than the guard test does; a text round is in flight. **S413** (`.gitmodules` to doctest's https URL): its fast check reproduced every experiment and found three sentences that say more than was shown; second round in flight. **S414** (the data index) is with its implementer. S126's landing and S351 are still held behind the owner's two questions of the 17:47 section.

## 2026-12-06 22:08: S385's reading is committed with (6) owed; seven questions and five proposed decisions for the owner; S411 to S414 filed; S405 in its last gate

- **S385, the provenance audit, has read accepts (1) to (5) at `7f54092`** (this commit), in three readings after two fast checks; the third reading's delta was read by the coordinator, with four claims re-run. It stays in `plan_current/` with no `done:` stamp until (6), the re-run at the commit S392 names. `adocs/data/S385_provenance.py` traces all 1936 tracked paths on 126 rows (110 single-file rows, 15 rules, 1 refusing row over `tests/third_party/**`); every third-party file and accept (2) subject is pinned by sha256 or gitlink except five rows naming a party in files the project edits (and `src/bb_tables.hpp`), stated in their notes. It exits 0 at the commit and on the commit with its own diff, refuses each planted fault (an uncovered path, an empty row, a moved pin, a new vendored file), passes an edit to an unpinned file by design, and `--since 7f54092` lists what changed for accept (6) to read. No engine's code or table was found copied into `src/`, `tools/` or `tests/`; the fitted evaluation families trace to the project's own fits. Eighteen findings, in the step file with evidence: high F1 `UCI.txt`; medium F2 the CC0 book's games all tagged Stockfish, F3 CCRL rows in 49 files, F4 rampart copied before upstream stated a licence, F5 3833 inherited `src/` lines, about 1140 of them (about 1233 with `bitboard.hpp`'s table-layer lines) where the 2026-09-10 audit's text records no comparison, F16 five literal tables in `bb_tables.hpp` of unsettled origin, F18 `phase_value` unfitted with no origin stated; low F6 to F15 and F17. Seven questions wait on the owner (Q1 `UCI.txt`, Q2 the book, Q3 the CCRL rows, Q4 extending the tutorial comparison, Q5 the leaked-prompt quotations, Q6 rampart's terms, Q7 `phase_value`). Five decisions are proposed; F14 and F17 join S386.
- **Filed from its findings:** S411 (F16 and F17: the five typed mask tables in `src/bb_tables.hpp` derived from the geometry, behind S126's landing), S412 (F6: the perft fixtures name their sources), S413 (F7: the doctest submodule fetched over https) and S414 (F13: the data index made whole). S386's step file is amended with F14 and F17. The step for F4, rampart's fixtures, is filed when question 6 below is answered, because its form is the answer's.
- **The coordinator rules none of what follows.** Each question is a reading of a third party's terms or of the COPYING rule, which S385's excludes and DEC-104 leave to the owner. None stops work before S392, where every finding must be a step or a decision; question 7 is best answered before S126 closes, because a change to the phase weights is measured on the refitted evaluation.
- **S405** is in its implementer's last gate on its own worktree (by its report 87 of 87 in each build at 21:56, and a mutant table re-run after it found its first one void, 344 of 344); its fast check follows. S126's landing and S351 are still held behind the owner's two questions of the 17:47 section.

**Seven questions for the owner, from S385.** Each is whole, in DEC-265's form with what every option leaves unmeasured, in S385's step file under "Questions for the owner"; this is the compact form.

1. **Does `UCI.txt` stay in the tree?** It is the 2006 protocol text copied from Shredder's download; the page says the protocol can be used without licence fees and the specification is a free download, and says nothing of copying the text; no decision admits it. (a) Keep it by a decision quoting the page: minutes, and the tree redistributes the text without a stated grant. (b) Remove it and cite the URL with the archive's sha256, rewording the comments and tests that cite it by line: about an hour inside S386; the tree loses its offline copy. (c) The owner asks the author: an open wait before the cut. Recommended: (b).
2. **Does the built-in book stay, given that all 34700 of its source games are tagged Stockfish against Stockfish?** The book is CC0, checked three times; it is linked into the binary, `OwnBook` is off by default and no recorded measurement played a book move; DEC-131 speaks of the build path, not of where the lines came from. (a) Keep it, a decision recording the tags and that it is play-time data, neither a table nor a training input: minutes; a broad reading of DEC-016's "another engine's output" rejects it. (b) Replace it with lines made here by `datagen` and `tools/make_book`: a step and a short run; a narrower book nobody measures. (c) Drop the built-in book: a step, and the UCI surface changes. Recommended: (a).
3. **Do the CCRL list quotations stay?** 49 tracked files hold rows of the list (the three windows the anchors were chosen from, and 46 smaller files quoting their anchors' ratings); at least 29 more quote single figures in prose; the list's pages state no terms. (a) Keep them, a decision naming source and dates and that no terms are stated: minutes; the tree republishes a compiled list without stated terms. (b) Trim the three windows to the rows used and move the full pages to the owner's archive: a step; a re-derivation from the full window no longer runs from the tree. (c) Replace the windows by URL, date and digest: the verdicts that name them are no longer checkable from the repository. Recommended: (a).
4. **Is the comparison against the tutorial engine extended before the version?** 3833 `src/` lines were last written on `bitboard`; the 2026-09-10 audit compared the core at 0.00 % overlap and its text records no comparison for about 1140 of them (openings, utils, `log.hpp`, most of `data_structures.hpp`, the transposition table, the five mask tables), about 1233 with `bitboard.hpp`. No step may read that source without the owner's word (DEC-104). (a) Authorise a clean auditor to compare those lines at the release candidate, as the 2026-09-10 audit did: one session, no machine; it shows no authorship and may delay the cut with findings. (b) Accept the 2026-09-10 record by decision and let S411 settle the five tables: minutes; about 1108 lines ship unexamined. Recommended: (a).
5. **Do the quotations from leaked agent prompts stay in the comment study?** Two documents quote a sentence or two from system prompts they label as from an extraction or leak. (a) Keep them by decision. (b) Paraphrase and link, keeping the vendor-published quotations: about an hour. (c) Remove the passages: the study loses that evidence. Recommended: (b).
6. **Do the rampart test fixtures stay, and under which terms?** The eight files are byte-identical to upstream's commit of 2024-10-23, when upstream stated no licence; upstream added MIT on 2025-11-03; the tree has a credit line and no notice. (a) Keep them, add upstream's MIT notice and a decision that the project reads the later grant as covering the copy: under an hour; the notice does not cure it if the grant does not reach back. (b) Replace them with upstream's current MIT files and the notice: a step; test inputs change before the release and a case may disappear. (c) The owner asks the author. Recommended: (b).
7. **How is `phase_value` settled?** The game-phase weights `{0, 1, 1, 2, 4, 0}` have been in the engine since S009, no fit has touched them and nothing states where they come from; DEC-084 as amended by DEC-105 says no constant ships unfitted and an engine's number is not even a seed. The same four numbers are written a second time in `men_in_phase_units`, which keys S124's endgame cells and the mop-up gate. (a) Admit them by decision as the definition of game phase: minutes; if the numbers are an engine's, the decision keeps one. (b) Fit them with the project's tools behind S126: the tuner does not fit a multiplicative weight today, the stored corpora carry phases under the old weights, and S124's cell boundaries move or are decoupled; tooling, a run and an SPRT. (c) Derive them from the engine's own fitted material values and SPRT the change: a step and an SPRT, the same second site; a derived value is still not a fitted one, so it too needs the owner's word, and a regression would send the evaluation back to a refit under the new weights. S385's reader recommends (b) seeded by (c). **The coordinator recommends (c) now and the fit carried to phase three by name**: (b) is tuner work inside a phase that is closing, on an evaluation the network replaces in phase two.

**Five decisions S385 proposes, the owner's to take.** D-a: `tests/doctest` v2.4.11 and `tests/third_party/nlohmann` v3.11.3, both MIT, are admitted as test-only third-party code, pinned by S385's table (recommended: yes). D-b: splitmix64's constants, transcribed from its author's public-domain reference, are admitted as an algorithm's defining constants in `src/bitboard.cpp` and the tests (recommended: yes). D-c: whether reading another engine's source to establish a fact, and quoting a line of it as evidence, are inside DEC-104, and whether the eight documents that do so keep their quotations or paraphrase them (S385's F15). D-d: the owner states moltke's author and licence where `AGENTS.md` names it. D-e: the owner states `LICENSE`'s year and holder (it reads 2021, before the first commit of 2025-02-26) and the holder for the bare copyright line in `tests/debug_perft_app.cpp`, at S390 or S392.

## 2026-12-06 19:29: S406 closed, nothing deleted, two questions for the owner on what it settled; DEC-403; S405 in progress; S126's landing and S351 still held

- **S406 is closed** (this commit), in two rounds after two fast checks; the coordinator's gate on the commit ran both builds and the format check, the step's own worktree having run only what needs no compile. Nothing deleted from `.tuning/` or the owner's folder; 27 archives added, each built under `.tuning/coord/S406/build/`, `xz -t` and `sha256sum -c` passed there, members held to the manifest, moved then sidecar, `sha256sum -c` again in the folder; the folder listing before and after differs only by those 54 names. (a) Five of the seven trees in `coord/S119_files` and `coord/S101` rebuild from commits and read TREE-SAME (`adocs/data/S406_trees_rebuilt.md`); `guards_clone` (scratch `f19b29f`) and `costtree` are archived as sources, extracted whole and compared; neither unit becomes a candidate (the table holds by archive; 33.5 MB and 317.4 MB of files that are not binaries stay unheld, mostly `guards_clone/.git`, whose only commit missing from the main repository is `f19b29f`, a 74865-byte bundle). (b) Rulings proposed, none decided (`adocs/data/S406_rulings.md`): all final but `S124_adjudication.py` (S126 runs it), the five links proposed final; **the owner's question is below**; if ruled, at most thirteen units become candidates and `coord/S101` only loses its hold; `--verify` passes on the thirteen (2026-12-06 18:55 and 18:56); nothing makes the table read a ruling yet (proposed step). (c) The 51 unnamed runs named and archived, none scratch (`adocs/data/S406_unnamed_runs.tsv`; the six held by content name their members). The table reads S406's step file as no record and another step's file as a record (self-test 149, red first; cuts 171 of 171). Re-derived 19:26 on `ed693f8` with S406 done: the 51 `archived whole`, no `no record` left, `coord/S119_files` `archived in part`, `coord/S406` `not a run` (the fast check's `rv/` is down to 2.2 MB), A1 and A2 S358's line for line; `--verify` OK on the 51 and on S358's thirteen candidates at 18:35 and 18:37. Against round one's 18:09 reading only S407's landing and S406's close moved anything: `coord/S126` has six more records (S407's), still `hold`; `coord/S407` is named by S407's done file and still reads `not a run`, as the table's rules want for a closed step's coordination folder with no match in it.
- **DEC-403 is the coordinator's ruling at this close, shown to the owner**: the archive table reads S406's step
  file as no record, by name, as it reads S358's; nothing else of S406 and no other step's file is excluded.
- **Two steps wait for the owner's answers below and are not filed**: the table reads the owner's rulings from a
  tracked list (on the first question, unless the answer is "keep every read"), and the two tree units brought to a
  candidate or ruled kept (on the second).
- **S405 is in progress** in `/home/max/ws/chesso-s405`; its mutant table (344 cuts) was still running at this
  close, expected to end about 20:30. **S126's landing and S351 are still held** on the owner's two answers of the
  section below (S407's question in its final form, and the flat-column question).

**First question for the owner, from S406.** **Do you rule final the readings S406 proposes final? Fourteen units would lose every hold; thirteen of them could
then become removal candidates once the table reads the ruling, and `coord/S101` would only lose its hold.**

*Why it is needed.* S358 found fifteen units in `.tuning/`, 3351924736 bytes, held only by a tracked script's read
or by links into one. Of the 25 hold reasons, 16 run through a text file tied to the script that names the unit
(`S347_machine_hours.txt`, S258's pair lists, the mate-PV and gauntlet readings' outputs), 8 are a literal in the
script's code, and one is `coord/S152`'s five links. Twelve units are already held whole by archives and
`coord/S263_files` whole but for 15 binaries. `coord/S101` is not: 9782 files that are not binaries, 317431319
bytes, `guards_clone/.git` the bulk, are in no archive, so no ruling here makes it a candidate (proposed step 2 is
about it). Whether a reading is finished is a judgement about the project's future work, not something the files
show, and a release is the owner's (DEC-386 (6)). S392's cut would otherwise meet them undecided.

*The proposal* (`adocs/data/S406_rulings.md` has each reason). Final: `S347_machine_hours.py`, `S258_reread.py`,
`S379_census.py`, `S152_gauntlet_reading.py`, `S375_reading.sh`, `S380_causes.py`, `S380_stage.sh`,
`S335_findings.sh`, `S336_records.sh`, `S124_partA_segments.py`, `S121_sprt_mate_pvs.py`, `S296_sprt_mate_pvs.py`,
`S267_gauntlet_reading.py`, and the five links in `coord/S152` (S152's smoke fixtures). Kept: `S124_adjudication.py`,
which S126, open, runs against part A's run. Each final reading's step is done and its output committed; only S126
and S372 among the open steps cite any of these scripts, and S372 takes S347's method and committed table, not its
inputs.

The units, by name with bytes on disk, and what each would read if you rule as proposed:

| unit | bytes | held by | would read |
|---|---:|---|---|
| `spsa_s261_20261013_123913` | 183042048 | S347 | A1 |
| `sprt_s136_20261028_003559` | 128708608 | S347 | A1 |
| `sprt_s292_20261022_232728` | 145539072 | S347 | A1 |
| `sprt_s296_20261027_000443` | 113258496 | S347, S121's and S296's mate-PV readings | A1 |
| `sprt_s097_v1_20260921_045106` | 115494912 | S258 | A1 |
| `sprt_s236_v2_20260923_180311` | 234119168 | S258 | A1 |
| `s152_second_20261202_175610` | 234065920 | S379 | A1 |
| `s375_ext_10_0.2_20261203_125817` | 142233600 | S379 | A1 |
| `s152_gauntlet_20261202_133616` | 185393152 | S379, S152's reading, S375's reading | A1 |
| `s380` | 229273600 | S380's causes and stages | A1 |
| `s335` | 146374656 | S335's findings, S336's records | A1 |
| `s267_gauntlet_20261201_070037` | 101142528 | S267's reading, five links | A1 |
| `coord/S263_files` | 196071424 | S347 | A2 (15 binaries, 20496472 bytes, in no archive) |
| `coord/S101` | 1043001344 | S347 | `archived in part`, no candidate: loses its hold only (317431319 bytes not binaries in no archive) |
| `sprt_s124_20261112_060554` | 154206208 | S124's two readings, one kept | held |

*What each answer implies.*

- **A. Rule as proposed** (recommended). Thirteen units can become candidates, twelve A1 (1958645760 bytes) and
  `coord/S263_files` A2 under `--allow-binaries`, but only after the step that teaches the table to read rulings
  (proposed; until then nothing moves), and removal stays a second ruling on the re-derived list. `coord/S101`
  loses its hold and stays `archived in part`. Cost: that step, agent work and minutes of machine. Risk: re-running
  any of these readings later needs its unit restored first, one `tar` command each (the candidates file prints
  it); until another machine holds the archive, the folder and the runs sit on one filesystem (DEC-401 (4)). A
  re-run that forgets the restore does not always fail: `S347_machine_hours.py` finds `coord/S263_files` and
  `coord/S101` by walking `.tuning/` for pid files, so after a removal it silently drops their rows (it stops only
  on `spsa_s261`, its one literal, and its three SPRT rows come from `git log`).
  Unmeasured: no unit has been removed and restored. `--verify`, every archive read whole, was run on the thirteen
  on 2026-12-06 and passed: the twelve at 18:55:00, `coord/S263_files` under `--allow-binaries` at 18:56:57. DEC-401
  (2) asks for it again just before any removal, so today's pass covers nothing then.
- **B. Rule some final, unit by unit.** A unit becomes a candidate only when every one of its holders is ruled final;
  `sprt_s296` and `s152_gauntlet` have three holders each, `s335` and `s380` two scripts, `s267_gauntlet` a script
  and the links. Cost: as A. Risk: a partial ruling can release fewer units than it seems to, since one kept holder
  keeps the unit; each ruling has to be read against the unit's hold lines in the table. Unmeasured: how many units
  and bytes a given subset releases is not computed here; the table gives it once it reads the list. `--verify` as
  in A, for the units released.
- **C. Keep every read.** Nothing moves; 3351924736 bytes stay on the disk, 2154717184 of them (the thirteen)
  otherwise candidates. Cost: nothing now. Risk: S392's cut meets them held and has to find its space elsewhere or
  ask again; the question comes back at every cut. Unmeasured: whether S392's cut needs these 2.15 GB; S406 did not
  measure the disk's need.

Recommendation: A. Every proposed-final reading has its output committed and no open step re-runs it over the raw
run; the one read an open step needs, S124's adjudication for S126, is kept. Its weakest point: "no open step
re-runs it" is a search for each script's and unit's name over the open steps. Nine of the thirteen proposed-final
scripts take the run they read as an argument (S152's and S267's gauntlet readings, S121's and S296's mate-PV
readings, `S124_partA_segments.py`, `S380_causes.py` and `S380_stage.sh`, `S375_reading.sh`, `S335_findings.sh`
through its `DIR`), and DEC-401 (5) puts such a reading beyond any search of the tree. A step not yet written, or a
re-run by hand, could give one of them its run without naming it. By the committed outputs and done files, seven of
the twelve A1 units were given to one of the nine that way: `sprt_s136` (`S296_sprt_mate_pvs.py`,
`S136_sprt_mate_pvs.txt` lines 47, 70, 89, 127), `sprt_s296` (`S296_sprt_mate_pvs.py`, `S296_sprt_mate_pvs.txt`
line 42 on; `S121_sprt_mate_pvs.py`, `S121_sprt_mate_pvs.txt` line 465), `s152_second` (`S375_reading.sh`, S375's
done file lines 526 and 801; `S152_gauntlet_reading.py` as `--beside`, `S152_second_reading.txt` line 1;
`S380_causes.py`, `S380_zero.txt` line 18), `s375_ext_10` (`S375_reading.sh`, `S375_ext_10_reading.txt` line 1;
`S380_causes.py`, `S380_zero.txt` line 19), `s152_gauntlet` (`S152_gauntlet_reading.py`, `S152_gauntlet_reading.txt`
line 1; `S380_causes.py`, `S380_zero.txt` line 17), `s380` (`S380_stage.sh` and `S380_causes.py`, `S380_ledger.tsv`)
and `s335` (`S335_findings.sh`, `S335_findings.txt` lines 11, 64, 117). The table credits `s152_second` and
`s375_ext_10` to `S379_census.py`'s literals alone and `sprt_s136` to S347 alone. The class reaches past the thirteen
scripts too: `S152_reading.sh` took `s152_second` and `s152_gauntlet` as arguments (`S152_second_reading.txt` and
`S152_gauntlet_reading.txt`, line 1 each) and is outside any ruling, because no hold line names it for them; so is
`S267_gauntlet_solve.sh`, given `s267_gauntlet` (`S267_gauntlet_reading.txt` line 7). If such a re-run happens, the
cost is a restore before it, which DEC-401 (5) already requires; S347 shows that a re-run without one can also pass
quietly with rows missing. `S258_reread.py` and `S379_census.py` find their runs by fixed lists and stop on a missing
PGN; S347 walks `.tuning/` and `git log` and has one literal.

**Second question for the owner, from S406: what becomes of the two tree units?**

- **Why it is asked.** `coord/S119_files` (828116992 bytes) and `coord/S101` (1043001344 bytes) hold files that are
  not binaries and that no archive holds: 4782 files, 33543446 bytes, and 9782 files, 317431319 bytes, of which
  `guards_clone/.git` is 310484008. So neither can become a removal candidate whatever is ruled on the readings,
  and S392's cut meets them undecided. Five of their seven source trees rebuild from commits the repository holds
  (`adocs/data/S406_trees_rebuilt.md`); the other two have their sources archived. Whether a scratch clone's
  repository is worth keeping is not the agent's to settle.
- **(i) Keep both on the disk.** Nothing changes; 1.87 GB stay, and the question returns at the cut.
- **(ii) Archive the files that are not binaries, by S358's procedure** (recommended). About 351 MB more in the
  owner's folder; each unit then reads archived whole but for its binaries and can become a candidate under
  `--allow-binaries` on a later ruling. No rule of the table changes. Leaves unmeasured: nothing beyond what
  `--verify` reads.
- **(iii) The table learns that a tree rebuilt from a commit counts as held.** A new rule with its self-test and
  cuts; nothing more is archived for the five rebuilt trees. Risk: the table then trusts a recipe and a digest
  where today it trusts bytes in an archive.
- **(iv) The scratch commit kept as a bundle in place of `guards_clone/.git`.** Of that clone's 1228 commits only
  its head `f19b29f` is missing from the main repository, counting what its refs reach; a bundle of it is 74865
  bytes. 23 more commits are reachable only from its reflog and are not in the bundle. By itself it leaves the
  unit `archived in part`: it needs (iii), or a ruling that the bundle stands for the `.git`, with it.
- **Recommendation: (ii).** It is the procedure already proved 27 times in this step and adds no rule. Its weakest
  point: 310 MB of archive for a `.git` whose only content the main repository lacks is one commit.

## 2026-12-06 17:47: S407 closed, the owner's question on `test_tuner_gradient` put in its final form; S409 and S410 filed; S405 and S406 in progress; S126's landing and S351 still held

- **S407 is closed** (this commit), rounds two to four on three checks; round four, text only, on the third check's
  ten notes. Read on the workstation in five configurations (GCC Release, Debug and portable; clang 22 Release and
  Debug) of four trees: `49af12c`, S126's landing, the landing with 1132's pair alone (la), landing plus a3. Eight
  configurations of three of them as round two read. Nothing the test reads changed between `49af12c` and `86098fd`.
- **`49af12c`**: portable Release and GCC `-O0` read the factor case red, 6.53854e-6 at 484. The red needs
  `error_range`'s square and the score tapers unfused together; every other score group with the square unfused
  reads green.
- **D, the same difference computed without the double sums' rounding**, in two forms, exact squares (D(iii)) and
  row by row (D(iv), no `fma`, no `volatile`, no wider type). They read every case green on all four trees in the
  five configurations, within 3.2e-16 and 2.8e-12 of a `__float128` difference.
- **S126's routes, side by side**: a3 alone (on the ruling, 1.13 times under, 655 and 484 one rounding from red);
  D alone (1.17 times under from 1132's truncation, five plants read green, all 1132 at -1.5e-6); D and a3, or D and
  1132's pair alone (11.8 times under, the same worst); a3 now and D after (route 1, then route 3). 1132's pair
  cannot land before D: la is red in today's form. In D's forms the clamp rule picks +80, so `CLAMP_PUSH` moves.
  What waits is S126's H1 (81.53 +/- 19.41 Elo, 742 games, 8+0.08); waiting costs no measurement.
- **The owner's question is put** (the S407 step file). The recommendation: D's step first, closing on the
  workstation with D(iv) and handing the Mac's reading to S403; then S126 by route 4, D and 1132's one pair,
  `CLAMP_PUSH` +80; E and a portable test path as fillers. Its weakest point is that S126 waits for D's step and
  that the pair is taken on a column D reads green.
- **TESTS not owed by rounds three and four**: only `adocs/` text and data changed. Round two's gate (82/82 both
  builds) stands; the coordinator's gate runs on commit.
- No `src/`, `tests/` or `tools/` change. The step's worktree and its branch are removed at this close.
- **S409 and S410 are filed from S407's findings** (DEC-171, fillers either way): S409, a weekly `gate_extra.sh`
  stage that builds Release with `CHESSO_ARCH=portable` and runs the fast label, after S126's landing; S410, the
  clamp case hears a curve input only above a stated floor, with S394. S407's other proposed steps (D's step, the
  explicit `fma` fallback, the Debug stage's entry) are filed on the owner's answer and not before.
- **S405 is in progress** in `/home/max/ws/chesso-s405`: the gate names the signal that stopped it, refuses a
  symlinked `Log |` path in both modes, the gate test is split further (`probe`, `stops`) and a guard holds that
  `src/` starts no process: 87 fast tests on its tree. Its mutant table (344 cuts, 4 jobs) is running, expected to
  end about 20:30; TESTS, the real gate and the hand-back follow. One Bash call of its implementer was denied by the
  permission classifier at 16:46 (a kill list built from `ps | grep`); it was not worked around and the owner was
  told.
- **S406 is in progress** in `/home/max/ws/chesso-s406`: what S358 left held or unnamed; it deletes nothing and
  compiles nothing before S405's table ends.
- **Still held, nothing committed:** S126's landing (on this question and on the flat-column question of
  2026-12-05, which stands as put: A scope S124's and S102's clause to their own families, recommended; B move
  the pair for 1163 before S124's block; C leave the two programs exiting 1), and S351 behind it.

**The question for the owner, S407's. It replaces question 1 of 2026-12-05 on S126's landing: the four options put
then (three pairs, one pair, change the metric, accept the red) are no longer the ones to answer.** The whole text,
with every reading named, is `adocs/plan_done/S407_debug_reading_of_tuner_gradient.md`, "The owner's question".

*How does `test_tuner_gradient` meet the rounding floor of its double sums, with which fixture pairs, and in which
order with S126's landing?*

- **Why it is asked.** S126's landing reads two of the test's cases red in every configuration (parameters 1132 and
  1163), and DEC-371 (9) makes a recurrence on the 1e-6 the owner's stop. S407 found the cause: on a column with a
  tiny gradient, one rounding of a side's summed error is a large relative error. It also read D, the same
  difference formed without that rounding: the same metric, step and 1e-6, a change to the test and to nothing the
  engine runs. Whether the test changes, whether pairs are added, and what lands first are not the agent's to
  settle.
- **What waits, and what waiting costs.** S126's H1: 81.53 +/- 19.41 Elo over 742 games at 8+0.08, an early stop
  and upward-biased (DEC-063). No route touches `src/`, so the binary, `Bench: 4299093` and the H1 stand through any
  rebase and no match is owed. Waiting costs time only: the gain and everything behind it (S351, the `src/` fillers,
  the drift points) wait for D's step.
- **Route 1, a3 alone.** Three fixture pairs, `CLAMP_PUSH` +40 to +60. Lands on the ruling. Worst 8.83e-7, 1.13
  times under the bound. Risks: parameters 655 and 484 sit one rounding from red in every configuration; ten
  planted errors of 1.5e-6 read green; +60 meets its own script's clause by 1.03 times; it is the class DEC-361
  rejected, a further pair per recurrence.
- **Route 2, D alone.** `check_differences()` forms the difference row by row; no pair; `CLAMP_PUSH` +80. Lands
  after D's step. Worst 8.53e-7 at 1132, 1.17 times under, from the step's own truncation, which D does not answer;
  five planted errors read green, all at 1132 at -1.5e-6.
- **Route 3, D and a3.** Worst 8.46e-8, 11.8 times under, no planted error of 1.5e-6 or more read green. Two of the
  three pairs buy nothing under D.
- **Route 4, D and the one pair for 1132.** Route 3's readings with one pair. Risk: the pair is taken on a column D
  reads green, and DEC-316's rule for adding rows was written for a red.
- **Route 5, a3 now and D after.** Lands on the ruling as route 1 and ends as route 3; `CLAMP_PUSH` and the goldens
  are re-derived twice. The one pair for 1132 cannot land before D: with it alone today's form still reads red.
- **`CLAMP_PUSH` moves under every route.** It is a fixture input picked by its recorded script (DEC-142), not a
  tolerance. At +80 more rows bind and every row sits farther from the kink than at +60.
- **For every route with D, a sub-choice.** (i) D's step closes on the workstation in the row-by-row form, which
  needs no `fma`, no `volatile` and no `long double`, and the Mac's reading becomes a clause of S403's session on
  the MacBook; risk: a red found on the Mac after S126 has landed. (ii) D's step waits for the Mac's reading; cost:
  S126 waits for a hand-off between the machines, days.
- **For the builds no gate runs** (GCC Debug and portable read `49af12c` red at 484): the step file's part two
  lists the options. With D taken nothing more is needed there but two fillers, S409 and a Debug-stage entry at the
  unchanged 1e-6 (which amends DEC-167 (2) and is filed on the answer). Without D, the fallback is an explicit
  `fma` in `error_range`.
- **Recommendation: D first by (i), then S126 by route 4.** The implementer and the independent reviewer both
  arrive there. D removes the rounding class; the one pair answers the truncation left at 1132 by DEC-316's own
  remedy; nothing sits near the bound and no planted error is missed.
- **Its weakest point.** The H1 stays out of the tree for the length of D's step, a few agent hours by estimate and
  not measured; and the pair is taken before a red, a reading of DEC-316 that is the owner's to give. If the owner
  will not wait, route 5; if the owner holds "no pair without a red", route 2.
- **What each answer starts.** Any route with D: D's step is filed and done first, S403 gains the Mac clause under
  (i), and S126's landing is rebased onto it. Route 1 or 5: S126 lands on the answer to this and to the flat-column
  question, and its two drift points follow the same day.

## 2026-12-06 15:00: S404 closed, S408 filed, S403 and S405 amended; S407 in its second fast check; S126's landing and S351 still held

- **S404 is closed** (this commit; filler under DEC-171), round two on the fast check and the coordinator's rulings
  D-a to D-e. `tools/gate.sh` now asks S400's two questions outside `src/`, in both modes, before the suite, in
  each mode's words: no file git does not track, ignored or not, under `tests/`, `tools/` or `cmake/`, nor at the
  root as `.clang-format-ignore`, `PreLoad.cmake` or `Platform/` (`__pycache__/*.pyc` and `tools/gate.sh`
  excluded); the same inside the `tests/doctest` submodule, asked in its own repository, its own submodules after
  it, a gitlink directory with no checkout refused when it holds files, in a refusal of its own whose `--message`
  remedy is removal (`git add` refuses a path in a submodule); and no flag hiding an edit at the root or under
  `cmake/`, `tests/`, `tools/`. The walk above the checkout is gone: a tracked root `.clang-format-ignore` holding
  no pattern is always the nearest one clang-format reads (checked on 18.1 and 22.1; 19 to 21 and 23, the pin,
  not), held present and pattern-free by the suite (case 70, with the real clang-format), not by the gate. Swap
  files, `.DS_Store`, emacs backups and locks under the asked directories are refused until removed (D-e). What
  the build, the suite and the format check read was traced with `strace` (the step file's table). Cases 65 to 70
  in a new `inputs` part and a fourth ctest entry, `test_gate_inputs` (83 tests in each build at `49af12c`, 84 on a
  main with S358); red first on `49af12c`'s gate, 72 failures. Mutants, `adocs/data/S404_script_mutants.py`:
  S400's 172, S404's G143 to G219 and G224 to G234 (G220 to G223 retired with the walk), the fast check's 24 under their ids, C01 to C04 over the root file: **288 of 288 killed** in 74 min at four jobs (load 2 to 7.7), each S404 cut by its case, every S400 row still red on its cases, every row shared with the first round's table red on the same cases but 70. Row G128 (S400's) is killed only at the run's load: it survived the first round's six-job run (load near 7) and once in the second fast check's 20-row sample (four jobs, nice 10, load 4.4 to 5.0), against 11 of 11 and 7 of 7 kills by hand; this table's run killed it. The ordinary path is byte-identical on five runs, the last over this step's own staged change; the
  by-ref sweep, 66 commits, reads the same verdicts from both gates with `tests/doctest` checked out and not; no
  worktree's state is refused. Cost to every gate run about 45 ms (`hyperfine -N`, load decaying 10.2 to 3.9: the block alone 47.5 +/- 0.7 ms against 1.1 ms for its preamble; a whole stubbed gate by ref 470.8 +/- 33.3 against 426.9 +/- 30.3 ms on `49af12c`'s). TESTS 83 of 83 in each build and the format check green at nice 10 under unshare; the real gate under `--message` on the staged tree read `GATE-DONE 4586026 (no src/ change, no signature owed)` at 14:13, before the stamp and a count correction (red first 70 to 72, two lines), after which the four document tests and the prose checks ran again green.
  - **S408 filed** (D-a options 4 and 5): `adocs/data/`'s import class closed and flags under `adocs/` asked.
  - **S405 amended** (append only): S400's G128 surviving twice at load, and `test_gate_tree`'s headroom at nice 10
    under load.
  - **S403 amended** (append only): the Mac session also runs the `inputs` part, for its bash 3.2 forms and as case
    70's first reading of the root `.clang-format-ignore` on the Mac's clang-format, its version recorded.
  - Sweeps of the S359/S400 form are refused by the gate (they laid files assume-unchanged under `tools/` and at
    the root); S404's sweep form is in its checks files.
- **Two fast checks.** The first read the gate code sound and no ordinary state refused, and "not fit" on two
  missing test rows (the walk's first step and the flag refusal's remedy unasserted), on a cost no decision
  covered, and on an option the hand-back left out: a tracked root `.clang-format-ignore` in place of the walk.
  The second reads round two fit to commit: on the real tree the format check hands clang-format the same 94 files
  with and without the root file, and with a `src/*` pattern above the checkout `49af12c` skips the 25 `src/`
  files where this tree checks all 94; 15 of its 17 fresh cuts killed, the two survivors equivalent on
  clang-format 18.1 and 22.1. A third pass, text only and read by the coordinator, says that S400's cut G128 dies
  only at a run's load and that the table's header note on it was rendered without a new run.
- **Ruled by the coordinator, shown to the owner (DEC-402):** `adocs/` stays unasked and S408 closes its import
  class; at the root only the three names a tool looks up are asked untracked; the doctest submodule is asked
  whole; the gate does not look above the checkout, a tracked pattern-free root `.clang-format-ignore` held by the
  suite does that work; an editor's swap file or a `.DS_Store` under `tests/`, `tools/`, `cmake/` or in the
  submodule is refused until removed, as under `src/`.
- **What the owner meets:** a commit gated while a file under `tests/` or `tools/` is open in an editor that
  keeps a swap file there is refused, naming the file; close the editor or remove the file. On the MacBook, S403
  now also runs the `inputs` part before the Mac's next gated commit: it is the first reading of the root file on
  the Mac's clang-format.
- **A deviation, reported to the owner:** the first fast check's harness ran `git submodule update` on an old
  commit whose `.gitmodules` names two `git@github.com:` submodules; git made one SSH attempt, which hung with no
  key and was stopped within about four minutes. Every later git command of a subagent runs under
  `GIT_ALLOW_PROTOCOL=file`.
- **In review:** S407 (why `test_tuner_gradient` reads red in a GCC Debug build and in a `CHESSO_ARCH=portable`
  Release build of `49af12c`), in its second fast check; its question for the owner comes with its close. The
  section below has the reading as it stood at S358's close.
- **Open for the owner, unchanged:** what may leave the working disk (the section below, whole); the two answers
  S126's landing waits on, S389's anchors, the three `AGENTS.md` changes, S373's choice (a), S129's route and
  S030's retirement for phase three; each stands whole in the sections below and in the step files they name.
- **Next:** S407's close and its question, then S405, S408 and S406 one at a time. S126's landing and S351 stay
  held on the owner's answers.

## 2026-12-06 14:44: S358 closed, S406 filed, nothing removed; the Debug reading of `test_tuner_gradient` is the owner's; S404 in review, S407 in progress; S126's landing and S351 still held

- **S358 is closed** (this commit), in seven rounds after six fast checks. The sixth (`S358_review6.md`) read round six fit to commit, no
  finding, four notes, and round seven, wording only, takes notes 1, 3 and 4; round six answered the fifth
  (`S358_review5.md`, which read round five not fit to commit on one finding: a cut of one test git call's `-C` acted on
  the repository holding the working directory). `adocs/data/S358_archive_table.py` finds the entries a tracked script
  reads and those a symlink points into, and holds them. A script also reads what a tracked data file tied to it by name
  records: the output beside it with its stem, or a file it names by joining a fixed list of literals to a suffix. That is
  how `S258_reread.py` opens each run's `out`, and two round-two candidates, `sprt_s097_v1_20260921_045106` and
  `sprt_s236_v2_20260923_180311`, are held. The plan's three shared views, `plan.md`, `status.md` and `decisions.md`, are
  no record. A reading given its run as an argument is beyond any search: the candidates file lists, per unit, the tracked
  files that name it and the `tar -xJf` that restores it, one per archive, by that archive's form, and the question says a
  re-run over a removed unit needs the restore first. `--verify` (the byte check that exits 1 on anything no archive
  holds) and `--manifest` refuse with exit 2 a unit whose path leaves `.tuning/` or passes through a symlink at all,
  before any archive is read. The self-test has 148 checks. Every write of its own helpers, a hard link's source included,
  is checked to lie in its temporary directory, which is also its working directory while it runs. Its git, its own calls
  and the script's, runs in an environment built from nothing, its search for a repository stopped at the temporary
  directory, and a guard stops the test before git runs if any other variable is set or a planted value differs; the
  test's own git calls run in the temporary directory and refuse a path argument outside it in four forms (absolute, after
  `--option=`, climbing, an existing name), while a new name under the test's link `up` gets through, which only an added
  call can make, no cut, and which reaches TMPDIR's top. Round five's test let a single cut, a git call that lost its
  `-C`, act on whatever repository held the working directory, and ctest and the mutant runner both start the test inside
  the checkout. All 166 single-site cuts in `adocs/data/S358_script_mutants.py` die against it (table in
  `S358_script_mutants.txt`), each run inside a decoy repository of its own, its working directory and TMPDIR inside the
  decoy, with a home and an inherited repository of its own; none moved, and the uncut test is first seen to start git
  through the runner's counter. 81 archives were added to the owner's folder in the step, 635579244 bytes; the folder
  holds 135, every sidecar passing. Nothing was deleted except the step's own build folder. The owner's question, in the
  step file's section (3) and whole below, lists the units with the bytes each frees and the archive and sha256 that hold
  each; the same list is in `adocs/data/S358_removal_candidates.txt`, read at 13:05 with the table, one reading of the
  commit's tree (rounds six and seven changed nothing it reads). A1 is 10 units, 1419927552 bytes in 8 archives; A2 adds
  three SPSA lanes, 513224704 bytes. The recommendation is to remove nothing now. Once the owner has confirmed the
  archives on a second machine, remove A1, after `--verify` passes on those units just before the removal. S406 is filed
  for what S358 leaves held or unnamed: the trees in `coord/S119_files` (which reads `open` while S406 names it) and
  `coord/S101`, the 15 units held only by a read or a link, and the 51 runs no record names. `coord/S267/RUNNING.md`, a
  stale marker of the finished S267, still names both `s267_gauntlet_*` folders as running state. Disk: 68463259648 bytes
  free of 481576673280 at 13:00.
- **Six fast checks.** The first read the list as holding units four tracked scripts still read, and "archived"
  as "at least one byte held". The second found `adocs/data/S258_reread.py` reading two listed units through a
  tracked list of paths. The third compared all 99 files of the 13 listed units with the archives (96 held at their
  own path, the three not held the A2 engine snapshots, as stated) and found the self-test writing a planted
  `.gitconfig` through `HOME`. The fourth found that an inherited `GIT_DIR` still took the test's git outside its
  temporary directory once a cut dropped the scrub loop, and asked for one reading true of the commit's tree.
  The fifth found that the test's git was guarded by its variables and not by where it runs: a cut dropping one
  `-C` would have made it act on the repository holding the caller's working directory, the owner's checkout when
  run from its root (shown on a decoy only; the checkout read clean at `49af12c` before and after every round). The
  sixth reads round six fit to commit with no finding: the one reading reproduces, A1 and A2 identical, `--verify`
  without a cache passed at 13:21 to 13:23 (A1 10 of 10; A2 3 of 3 with `--allow-binaries`), 166 of 166 cuts.
- **The user's `~/.gitconfig` was never written.** Its sha256 is unchanged across the step, and no other tracked
  test or script writes through `HOME` (searched `tests/`, `tools/`, `adocs/data/`: reads only). The self-test as
  shipped in each round was safe; what rounds four and five closed is an edit of it that would not have been.
- **Ruled by the coordinator, shown to the owner (DEC-401):** what makes a unit a candidate (archived whole, named
  by no open step, read by no tracked script, linked into by no held unit); a removal rests on `--verify` just
  before it; every finished run a record names is archived, whatever its size; the removal itself stays the
  owner's, asked below; S406 takes what the list leaves held or unnamed.
- **Until the owner rules, nothing is removed from `.tuning/`**, by the owner either: the candidates file is a
  dated reading, and `--verify` on the units named is the check just before any removal.
- **`coord/S267/RUNNING.md`** is left as it is: nothing under `.tuning/` is edited or removed without the owner's
  word.
- **Found by S404, the owner's to rule (DEC-371 (9)): `test_tuner_gradient` reads red outside the gate's builds.**
  On `49af12c` one case of eighteen, "the endgame factor's gradient is the derivative, chain rule in", reads
  6.53854e-6 against its 1e-6 bound at parameter 484 in a GCC Debug build and in a Release build with
  `CHESSO_ARCH=portable`; the Release builds the gate runs read 8.30801e-7, and no scripted path runs the test in
  either red configuration. No bound, step or fixture was touched. S407 measured it (its numbers reproduced bit for
  bit by its fast check, its text sent back for a second round): the difference is whether the compiler fuses a
  multiply-add, x86 clang reads Debug as Release, and S126's prepared tree with the three fixture pairs reads green
  in every build measured, with two columns within 1.25 roundings of the bound. The question, whole and with every
  option measured, comes with S407's close; nothing about S126's first question is decided by this.
- **In review:** S404 (the gate asks the build inputs outside `src/`), in its second fast check: the walk above
  the checkout is replaced by a tracked, pattern-free root `.clang-format-ignore`, on the coordinator's ruling.
  S407, in its second round.
- **Open for the owner, unchanged:** the two answers S126's landing waits on, S389's anchors, the three `AGENTS.md`
  changes, S373's choice (a), S129's route and S030's retirement for phase three; each stands whole in the sections
  below and in the step files they name. S403 is still owed on the MacBook before its next gated commit.
- **Next:** S404's close, S407's close and its question, then S405. S126's landing and S351 stay held on the
  owner's answers.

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

## 2026-12-06 07:22: S345 closed, S401 and S402 filed for phase three; S126's landing and S351 still held; S358 in progress

- **S345 is closed** (this commit; `2026-12-01_plan_adversarial-F12`). Its first two fast checks read "not fit to
  commit". Round two fixed round one's six findings. Round three removed a generator source identifier that round
  two had quoted, held every estimate's upper corner to the measured cycles, corrected the floor wording, and moved
  the re-take to S388.
  - **Part (1)** (`adocs/data/S345_tablebase_sources.md`): no description of the three-to-five-man Syzygy format
    exists that is independent of a generator's or prober's source. Sixteen sources were read and thirteen
    declined. Proposed: "keep as a different step", an own retrograde generator for three and four men. The answer is
    written into S129's file. The generator's step text, goal and accepts, is at the end of the sources file, to be
    filed only on route (A).
  - **Part (2)** (`adocs/data/S345_profile_audit.md`): a callgrind profile of `chesso bench` and pos11 on
    `02c12ad`. The profiled `.text` is byte-identical to the timed build, and its instructions are within 0.07 % of
    `tools/perf_counters`'.
  - **The five largest costs by source function** (bench / pos11; prologue apart):

    | | function | bench | pos11 |
    |---|---|---|---|
    | 1 | the expensive evaluation stage's own lines | 11.58 % | 11.49 % |
    | 2 | `negamax_at` | 9.52 % | 9.94 % |
    | 3 | the selection sort | 9.47 % | 9.11 % |
    | 4 | `generate_moves_body` | 4.44 % | 4.25 % |
    | 5 | `threat_terms` | 4.13 % | 4.46 % |
    | next | the slider lookups | 7.41 % | 7.10 % |
- **Filed for phase three**, each with INV-6's proof as its first accept:
  - **S401**, the move picker: the same first-maximum pick without a data-dependent branch. Estimate +4 to +10 %.
  - **S402**, a per-square magic entry with the shift precomputed. Estimate +0.8 to +1.5 %, under DEC-266's 2 %
    threshold and above every A/A floor measured here (0.14 to 0.78 %).
- **Ranked** (written into S032's and S030's files): S401; S032 (+2.2 to +4.6 %); S402; then S030 last (a guess,
  0 to +0.5 %, at and under the floors), **proposed retired**.
- **The release baseline** is re-taken on the frozen tree: S388's 2026-12-06 amendment, in its compile window. It
  records the three per-call numbers, and the inclusive count at the evaluation's two entry points, while both stay
  out of line. That count is the one a network is compared against, and S391's record cites the reading.
- **Open for the owner, for phase three:** S129's route (A own generator, recommended; B; C; D) and S030's
  retirement, in DEC-265's form below.
- **Three fast checks.** The first read the copying side clean and every profile figure reproducing byte for byte,
  and asked for the proposed steps to be filed, the per-call baseline relabelled, four sources added and two
  estimates derived. The second found one generator identifier quoted from a designer's post in the sources reading
  (removed, name and value; T2 now states the rule) and two upper corners above what their basis supports. The
  third reads fit to commit, with three notes not acted on: the audit's cross-check divides by the counters'
  instructions and says "the run's"; each upper corner is a ceiling that fits the measured cycles, not an expected
  price; S391's own file does not name the release reading, which S388's amendment and this plan's entry do.
- **Ruled by the coordinator, shown to the owner (DEC-400):** S401 and S402 are carried to phase three by name; the
  release's evaluation cost is re-taken on the frozen tree in S388's window and S391's record cites that reading;
  S129's route and S030's retirement stay the owner's, asked below. S126 has read H1, so S389 is played whatever
  lands; S401 still waits for phase three under DEC-392 (1) unless the owner pulls it forward.
- **Open for the owner, unchanged:** the two answers S126's landing waits on, S389's anchors, the three `AGENTS.md`
  changes, S373's choice (a); each stands whole in the sections below and in the step files they name.
- **In progress:** S358 (the archive pass) in its worktree; it deletes nothing.
- **Next:** S358's close; then S404 and S405, the gate's fillers, which wait on nothing. S126's landing and S351
  stay held on the owner's two answers.

**Question 1 for the owner, for phase three (DEC-265): Which route does S129 take in phase three?**

**Why it is asked.** S129 was kept on the condition that an independent description of the Syzygy format exists
(DEC-258: "If none does, the step stops and is retired by a decision"). S345 found none.

- The designer's own prose, his README and the wiki describe the design, not the file. Three spans of prose are in
  question: forum posts of 2013 to 2020, a 2018-2019 thread that outlines how the compression is stored, and a 2013
  thread on generation.
- The one text by the designer that reaches the file's layout (two posts, 2022-10-15 and 10-16) is written in his
  source's field names, with code fragments.
- A Stack Exchange answer says it is based on the probing code.

DEC-392 (2) carries S129 to phase three anyway, so its route has to be decided then. Two of the routes turn on how
the COPYING rule reads, which is the owner's call (DEC-381 (5) says so of its sentence on data). The agent cannot
settle it from the code or the record.

**What each answer implies.**

- **(A) An own retrograde generator, three and four men, inside the engine** (recommended). The step text, goal and
  accepts, is at the end of `adocs/data/S345_tablebase_sources.md`, to be filed if you choose this.
  - *Changes:* S129 becomes a generator plus probing of the project's own tables, built at start-up or per table on
    demand. There is no Syzygy file, no `SyzygyPath` and no prober.
  - *Costs:*
    - a generator from the literature (Thompson 1986; Wu and Beal 2001-2002);
    - a distance metric for conversion within the fifty-move rule (DTZ50, or the simpler DTM);
    - memory: 38 MiB at 2 bits or 152 MiB at a byte for all 35 tables;
    - then an SPRT with adjudication off, and DEC-143's A/A.
  - *Risks:*
    - start-up or first-probe time is unmeasured;
    - five-man endings such as rook and pawn against rook stay unanswered unless a five-man file format of the
      project's own follows (33 billion positions, 7.8 GiB at 2 bits);
    - the rating list may not admit tables an engine computes itself: DEC-085 and DEC-089 record no such condition,
      and nobody has asked.
  - *Unmeasured:* the gain, as for Syzygy at three to five men.
  - *Why recommended:*
    - it answers every ending DEC-381 lists as drawn from won positions except rook and pawn against rook, with no
      copying question;
    - it also plays where nobody supplies files (DEC-365's gap);
    - it subsumes the bishop-and-knight term carried with S129.
- **(B) Keep the Syzygy prober, admitting the designer's 2022 posts** as a description: T2 is waived for the
  format's own designer. What the posts leave open is recovered by black-box work on the freely redistributable
  files, with another engine's binary as the oracle (DEC-016 allows the binary).
  - *Changes:* S129's accepts stand.
  - *Costs:* unknown and large. The posts reportedly cover the WDL file only (a search summary's account,
    unverified). DTZ, the index function and most of the compression's serialisation would be reverse-engineered;
    the 2018-2019 thread outlines the latter.
  - *Risks:* the provenance story rests on a ruling that a text in the source's own identifiers is a description.
    The step can fail late.
  - *Unmeasured:* the gain, and whether the posts suffice for WDL.
- **(C) Fathom (MIT).** An exception to the COPYING rule, and a dependency. Refused before (DEC-258 (9)). Cheapest
  in agent time; the exception is the cost.
- **(D) Retire S129 outright.**
  - *Changes:* the conversion rates stay a stated limitation (S390's notes).
  - *Costs:* none.
  - *Risks:* nothing answers DEC-381 (3)'s endings except the carried bishop-and-knight term, which is unruled.

**Question 2 for the owner, for phase three (DEC-265): Is S030 retired?**

**Why it is asked.** S345 (3) ranks S030 last on the profile, and retiring a step is a decision; decisions belong to
the owner. The case:

- The move list does not miss: its code holds under 0.1 % of the modelled cycles in L1 misses on both workloads.
- A 16-bit move leaves the table entry at 18 bytes, three to a cluster, as now.
- Its worth is a guess of 0 to +0.5 %. That sits at and under the A/A floors DEC-266 reads a timing against (0.14 to
  0.78 % in the six sessions here), for a change across six areas with a known neutrality trap at the countermove key.

The agent cannot rule it.

**What each answer implies.**

- **Retire** (recommended).
  - *Changes:* S030 goes to a decision, and its file's history stays.
  - *Costs:* none.
  - *Risks:* if a later profile, on the network engine, finds the move's width matters, the step is rewritten from
    its file.
  - *Unmeasured:* the real speed change, which the profile puts at or under what this machine resolves.
  - *Why recommended:* a step whose guessed best case sits at the measured floors may not produce a verdict here, and
    it costs six areas of change.
- **Keep it carried** as DEC-394 has it.
  - *Changes:* nothing now; it waits for the network's accumulator code.
  - *Costs:* a re-read at phase three.
  - *Risks:* agent time on a change that cannot be shown to pay.

## 2026-12-06 06:45: S400 closed, S403 to S405 filed; S126's landing and S351 still held; S345 in its second round

- **S400 is closed** (this commit). `tools/gate.sh` now judges only the tree a commit holds, in both modes and
  before the suite: it refuses any file under `src/` that git does not track, ignored files included (until now
  `--message` asked nothing of the kind, and by ref S350's `--exclude-standard` passed `src/build-x.cpp`, which
  `.gitignore`'s `build-*` matches), and any `src/` path marked skip-worktree or assume-unchanged whose working
  file is not its index blob (read with `git hash-object`); clear a flag with one `git update-index --no-<flag>`
  call per flag, since git applies only one of two given together. What meets the first rule in practice is a
  Finder `.DS_Store`, an open editor's swap file or a tool's cache directory under `src/`; `DEV_MANUAL.md` names
  each and its remedy. Every run of a binary -- the bench, a cached parent's `uci`, the parent's bench -- ends
  within `probe_deadline`, 60 s from the run's own start, the Release `CHESSO_TEST_TIMEOUT` (bench 1.17 to 1.25 s
  measured native, portable and tune): the binary runs in a process group of its own and is killed with every
  child at the deadline, on output cut short, and by the exit trap on INT, TERM or HUP, with a `GATE-FAILED`
  naming it; a KILL to the gate leaves a hung binary running, so stop a gate with TERM or INT. No `timeout`, bash
  3.2 forms. A `Log |` path with a `.`, `..` or empty component is refused in both modes (none of the 48 in `git
  log` is). Cases 57 to 64 in a third ctest entry, `test_gate_tree`: red first, 54 failures on `83ed040`'s
  gate, every case among them; cases 1 to 56 unchanged and `ok` on both gates. The fast check's five real
  surviving cuts (a header passed by each `src/` rule, the deadline restarted after every line or counted from
  the gate's start, a mis-spelt log path past the first component) and its wording cut are killed by rows added
  in a second round. 172 of 172 mutants killed (`adocs/data/S400_script_mutants.py`: S359's 132, G38 and G39 re-cut,
  every S359 row and every row of S400's first table still red on its cases, and G103 to G142). The ordinary
  path is unchanged: `--message` with the real suites on S369's verdict commit and stubbed on a documents-only, a
  `Bench:` and a `No functional change` commit, calls and exits identical, output identical under S350's
  normalisation (raw where stubbed); 63 commits by ref read the same from both gates. `test_gate_script` reads
  about 30 s under `ctest` (S400 adds about 25 ms to each of its 108 gate runs) and `test_gate_tree` 24.6 to 28.2 s near idle (load 0.7 to 0.9) and at most 29.6 s under 12 busy loops:
  the next gate cases go in another part. No `src/` change. 81 fast tests in each build in S400's worktree (at
  `83ed040`); with S373's `test_sprt_tools`, which landed first, 82 from this commit on.
- **Unverified: the probe on the MacBook's bash 3.2**; S403, filed in this commit, runs the tree part there.
- **Ruled by the coordinator, shown to the owner (DEC-399):** every file under `src/` that git does not track is
  refused, ignored ones included, with no list of suffixes; the deadline is one constant, 60 s from each run's own
  start; a mis-spelt `Log |` path is refused and not read canonically; a KILL to a gate is documented and not
  handled. Two independent fast checks: the first left five real cuts and one wording cut alive (test rows only,
  added), the second reads fit to commit with two low cuts filed in S405.
- **Filed:** S403 (the gate's `tree` part on the MacBook's bash 3.2, before the Mac's next gated commit), S404
  (the build inputs outside `src/`), S405 (the gate's small remainders). Ids S401 and S402 are allocated to S345's
  two proposed steps and land with it.
- **S345 is in its second round** in its worktree (`/home/max/ws/chesso-s345`): its first fast check found the
  copying side clean and every profile figure reproducing, and asked for text only: the proposed steps filed, the
  per-call baseline relabelled, four sources added to accept (1)'s list, two estimates derived.
- **Open for the owner, unchanged:** the two answers S126's landing waits on (the tuner fixture's gradient test and
  the coverage programs' flat-column clause), S389's anchors, the three `AGENTS.md` changes, S373's choice (a); each
  stands whole in the sections below and in the step files they name.
- **Next:** S345's close; then S358. S126's landing and S351 stay held on the owner's two answers. The gate now
  expects 82 fast tests in each build.

## 2026-12-06 03:35: S373 closed, the zero recorded; S126's landing and S351 still held; S400 in progress

- **S373 is closed** (this commit; the methods study's proposal 3, not an audit). `tools/sprt_replay.py` recomputes
  the GSPRT LLR from every printed pentanomial block, from Van den Bergh's notes ([L9]), and holds it to the printed
  two decimals: all 36012 blocks of the 64 committed logs. On the 46 `{0, 5}` logs the cuts reproduce the study's
  section 1 exactly, and the 2-SPRT is censored on 45 of 46. `tools/sprt_sim.py`, on the latest A/A shifted by the
  GSPRT's own constrained fit, gives today's rule P(H1) 0.0434 +/- 0.0014 at 0 and 0.7849 +/- 0.0029 at +5. Its
  uncapped Wald test meets DEC-143 within two errors. Every candidate accepts a true zero more often than today's,
  so none clears (5)'s first branch: **the zero is recorded** and nothing of the stopping rule changed. Every
  candidate's P(H1) at 0 is also above 0.05 (lowest the 2-SPRT, 0.0522 +/- 0.0016). Under the prior (form B a
  deconvolved two-normal mixture, form A two-class) today ships 2.86 / 1.38 nElo per machine-hour and the cuts 3.69
  to 4.81 / 1.88 to 2.68. That figure scores a shipped zero as free, so it is read only against choice (a)'s bar.
  The reading is `adocs/data/S373_stopping_rules.txt`. The first fast check found 17 of its 33 mutants surviving
  and the second three more in the new helpers; the tests now pin every such line the two checks and the mutant
  script found: `test_sprt_tools` has 66 cases, 81 of 81 mutants are killed and one is argued equivalent, and the
  reading regenerated byte for byte after the prior's assembly moved into helpers, on `83ed040`'s `tools/ledger.py`
  too. 81 fast tests in each build.
- **Open for the owner: S373's choice (a)**, the false-accept rate for accept (5)'s second branch. The frontier is
  printed and was not read. At the recommended 0.05 the second branch reads zero as well, since every candidate's
  P(H1) at a true zero is above it; only a bar above the 5 % the `{0, 5}` test promises would let a rule through.
  The question stands whole, in DEC-265's form, in S373's file and in `.tuning/coord/S373/S373_v3_lines.md`.
- **`adocs/methods_study.md` is not edited**, being a dated document. Two of its section 1 figures are superseded
  by S373's reading: the replay counted 45 `{0, 5}` logs and 556630 games where the tree at `e3846e4` held 46 and
  557346 (S272's log, 716 games, missing from the study's scratch list; no cut figure moves), and its Brownian
  0.031 for today's P(H1) at zero reads 0.0434 +/- 0.0014 in the simulation (the fast check's estimate of the
  cause, not established: the check cadence and the exact LLR's uncapped excess).
- **`tools/sprt_sim.py`'s prior stage reads `tools/ledger.py`** (`read_seed`, `read_commits`, `parse_bounds`,
  `parse_nelo`); `test_sprt_tools`'s `LedgerCoupling` holds the calls. A new `{0, 5}` verdict adds a prior row and
  moves the simulation's figures, by design: the reading names its date and tree.
- **Unchanged since the entries below:** S126's landing is prepared and held for the owner's two rulings; S351 is
  written and reviewed and lands after it.
- **Next:** S400 (the gate judges the tree a commit will hold), in progress in its worktree; then S345, S358 in
  the Open list's order.

## 2026-12-06 02:45: S359 closed (DEC-398); S126's landing and S351 still held; S373 in its fast check's round

- **S359 is closed** (this commit). `tools/gate.sh` has a fourth rule (DEC-136): from `d6eaeb0` on, `plan.md`'s
  "Where chesso stands" and "What this costs" each carry the stamp `python3 tools/ledger.py --rev <parent> --stamp`
  prints, and the table and figures under "The ledger" are `--rev <parent>`'s output, the parent `HEAD` under
  `--message` and `<ref>^` by ref; and the ledger the commit itself leaves must print -- `--pending <message file>`
  under `--message`, `--rev <ref>` by ref -- so a bad override row or a verdict subject naming no step is refused in
  the commit that brings it, before the suite, in ledger.py's words (the fast check's F1); `--pending` ends the
  subject at a line of blanks as git's `%s` does, and refuses a block under a first paragraph holding a `#`-led
  line, which `git commit -F` keeps and `commit.cleanup=strip` or `-e` drop (the second fast check's G1, G2). The
  recording commit of a verdict passes when its parent is at its own ledger; the commit after it is refused until
  the table is regenerated and both sections re-derived and stamped at `--rev HEAD`. A verdict whose subject reads
  out garbled costs two commits after it (the override row with `plan.md` at `--rev HEAD`, then the corrected
  table). `tools/ledger.py` gained `--rev <commit>`, `--stamp` and `--pending <file>`. `plan.md`'s stamps and table
  are unchanged. Cases 44 to 56, in their own ctest entry `test_gate_standing` (`test_gate_script` keeps cases 1 to
  43 as before): red first, 48 failures on `08afa89`'s gate and 10 on S359's first gate, none in cases 1 to 43,
  which pass on both; `tests/test_ledger.py`'s 15 new `--pending` cases. 132 of 132 mutants killed
  (`adocs/data/S359_script_mutants.py`: S350's 57, G58 to G102 over the gate, 30 over `tools/ledger.py`). Every
  commit `d6eaeb0..08afa89`, and `83d4637`, passes by ref; `162777c` and older are not bound. `--message` adds one
  line and about 0.26 s; calls and exit identical on a documents-only, a `Bench:`, a `No functional change` and
  S126's a3 landing commit. Near idle under `ctest`, `test_gate_script` 20.2 to 29.3 s and `test_gate_standing`
  13.1 to 15.1 s, of 60. No `src/` change. 80 fast tests in each build from this commit on:
  `test_gate_standing` beside S364's 79.
- **Ruled by the coordinator, shown to the owner (DEC-398):** strict equality of stamp and table; the
  re-derivation DEC-136 asks lands in the commit after the recording one; the commit's own ledger must print; a
  verdict is committed with plain `git commit -F <file>`; a garbled verdict stays at two commits; a
  `standing_start` naming no commit reads "not bound" and case 50 pins the production value. The workstation has no
  `commit.cleanup`; **the Mac's git config is unchecked**.
- **At S126's landing** the recording commit passes as prepared (`Standing checked` at 68 rows, the block checked,
  `GATE-DONE 4299093`). **The commit after it owes the table and both stamps at 69 rows**: `python3 tools/ledger.py
  --rev HEAD` for the table and figures, `--rev HEAD --stamp` for the two stamps, both sections re-derived
  (DEC-136); until then every commit is refused before the suite. `S126_landing.diff` conflicts with `08afa89`
  itself in `DEV_MANUAL.md`'s goldens table (it predates S350's case-43 row): keep S126's four rows, then S350's.
  The decision that records the owner's two rulings is now DEC-399 at the earliest.
- **S373 (the stopping rule priced)** is written and reviewed ("fit to commit"), nothing committed: no candidate
  rule clears accept (5)'s first branch, and its implementer is adding the test cases the fast check asked for
  (17 of the reviewer's 33 mutants survived the fast test). Choice (a), the false-accept rate, is the owner's and
  open; at 0.05 the second branch reads zero as well.
- **Unchanged since the entries below:** S126's landing is prepared and held for the owner's two rulings; S351 is
  written and reviewed and lands after it.
- **Next:** S373's close; then S400, S345, S358 in the Open list's order.

## 2026-12-05 23:10: S364 closed; S126's landing and S351 still held; S359 in progress

- **S364 is closed** (this commit; `2026-12-01_tools_methods-F05`, `-F06`): `tools/spsa_driver.py run` refuses, by
  name, a fresh run into a directory holding `checkpoint.json`, `trajectory.tsv` or `engine.snapshot` (a dangling
  link included); a match checkpoint now stores `engine_sha256` and `--resume` refuses a snapshot that differs, is
  missing, or a checkpoint written before S364 (no field: that run cannot be continued, a new `--out` is needed).
  Every exit the process can catch ends on the marker, `ERROR: <type>: <message>` then `SPSA-FAILED` alone (SIGTERM
  143, SIGHUP 129 unless inherited ignored as under nohup, Ctrl-C 130); SIGKILL, a power cut, the `--crash-after`
  hook and argparse's exit 2 print none. Accept (2)'s literal `SPSA-FAILED <type>: <message>` is not met as
  written: a deviation the coordinator ruled on 2026-12-05. Observed: fastchess `-recover` scores a crashed, exited
  or disconnected engine's game as a loss (`[Termination "abandoned"]`) and exits 0, so it entered the gradient; the
  driver now voids an iteration whose games end outside the three endings `fastchess.sh` keeps (normal,
  adjudication, time forfeit) or number other than the iteration owes (`void_unless_counted`, the count its own); a
  void at k = 0 needs a new `--out`. No recorded lane read one (S085, S222, S231, S098 v1, S261: 60000 games each,
  normal/adjudication only); S124's lane was not a fastchess lane. `test_audit_spsa_run_directory` registered; 79
  fast tests in each build.
- **Ruled by the coordinator, shown to the owner:** the failure marker stays in two lines (`ERROR: <type>:
  <message>`, then `SPSA-FAILED` alone), a deviation from accept (2)'s literal text; and a void stops the run, since
  `--resume` replays the same perturbation and a replay inside the driver would loop on a deterministic crash.
- **Unchanged since the entries below:** S126's landing is prepared and held for the owner's two rulings; S351 is
  written and reviewed and lands after it.
- **Next:** S359 (the gate's rule on the plan's standing and cost stamps), in progress in its worktree; then S400,
  S373, S345, S358 in the Open list's order.

## 2026-12-05 22:10: S350 closed, S400 filed; S126's landing and S351 still held; S364 in review

- **S350 is closed** (this commit). By ref, `tools/gate.sh` now judges a commit only on a checkout of it. Before
  anything is built it refuses a tracked file that differs from `<ref>`'s tree (`git diff --quiet "$ref" --`) and an
  untracked file under `src/`, which the glob compiles. A DEC-220 block's log is read out of `<ref>`'s tree
  (`git cat-file blob`). `--build-parent` asks a cached `.ref-builds/` binary its `id name` and reuses it only when
  it names the parent's commit, clean and not tune; otherwise it refuses and gives the command that clears the cache.
  The three wrong comparisons were reproduced first on the unfixed gate: a false green by ref, a false green on a
  stale cache, false reds on a later-edited log. Cases 38 to 43 of `tests/test_gate_script.sh` went red first (27
  failures, all theirs; two rows of 42 pass there by design) and read `ok` after; 42 and 43 came from the fast
  check, which found the index never told from the ref for the log and no cache naming a commit that shares the
  parent's prefix. 57 of 57 mutants killed (`adocs/data/S350_script_mutants.py`: S362's 35 with G13 re-anchored,
  G36 to G57). `--message`, the ordinary path, against the unfixed gate: on S126's prepared landing with its result
  block (suite stubbed, bench real) the output and calls are byte-identical raw. On `5c695bf` with the real suites
  the calls and exit codes are byte-identical, and the output is identical once make's `-j8` target order and
  ctest's timing column are normalised; an A/A of the unfixed gate differs raw the same way. Both gated builds
  78/78 each under `unshare`, none skipped, format check silent. No `src/` change. Filed: S400 (`adocs/plan_todo/S400_gate_judges_the_tree_a_commit_holds.md`), what
  S350 found and does not fix, filler under DEC-171. 2026-12-01_adversarial-F04's `Status:` line moved to closed.
- **Unchanged since the entries below:** S126's landing is prepared and held for the owner's two rulings; S351 is
  written and reviewed and lands after it.
- **Next:** S364 (`tools/spsa_driver.py run`), written in its worktree and in its fast check; then S359, S400,
  S373, S345, S358 in the Open list's order.

## 2026-12-05 20:54: S397 closed; S126's landing and S351 still held; S350 in progress

- **S397 is closed** (this commit). `count` and `counts` of `adocs/data/S380_causes.py` refuse scripts that are not HEAD's
  blobs and write their intent and outcome to S380's ledger, `count` as the unit `count` with the ledger among its
  inputs, `counts` as the stage's unit, its outcome, when it counts or refuses the PGN, naming the PGN's sha256 and its
  count or refusal; the stage passes `counts` its method, unit and any supersede. Self-test 131 -> 153 ok, 22 checks
  added (20 red on `cfaea8c`'s functions, 2 passing on them by design), 12 mutants and the fast check's 3 `--supersede`
  survivors killed; `test_s380_stage.py`'s two exact-row checks re-pinned on ruling A, and two checks added pinning a
  relaunch under changed scripts (`run` 21 -> 23 ok). Known limitation, pinned as it stands and not fixed or filed: a
  unit relaunched under other scripts than its first `counts` run's is voided at `counts`, after its games, without
  `--supersede` (S380 closed, nothing runs its stage again). No S380 reading, ledger row or count touched; the live
  ledger's sha256 unchanged.
- **Ruled by the coordinator, shown to the owner:** the two exact-row expectations of `tests/test_s380_stage.py`
  name the new sequence (`launch, opened, done, played` and `launch, opened, done, void`), since the stage now writes
  the `counts` rows; filtering the rows out and writing them under another unit were refused.
- **Unchanged since the entries below:** S126's landing is prepared and held for the owner's two rulings; S351 is
  written and reviewed and lands after it.
- **Next:** S350 (`tools/gate.sh <ref>` and `--build-parent`), in progress in its worktree; then S359, S364, S373,
  S345, S358 in the Open list's order.

## 2026-12-05 19:37: S396 closed; S126's landing and S351 still held; S397 in progress

- **S396 is closed** (this commit). `adocs/data/S368_bounds.py --self-test` now kills a mop-up reach without its
  negative side: the `groups` mutant (`max(high, -low)` to `high`) and its closed-form counterpart (`S126_refit.py`
  `mopup_terms`, `max(above, below)` to `above`), both seen surviving first, each read 41 failures on 100 pawn-free
  draws (seed 396, every pawn array zero; the 300 draws of seed 368 had never put mop-up of either sign beside the
  pieces above stage one), and the self-test requires at least one such vector. Its random vectors run at the tree's
  widths and reaches again, each checked to hold them (red, 400 failures, on a planted reach and a planted width when
  put back on the fixture; a model capping an outpost's count at fifteen is caught on the planted reach, missed by
  S384's script); a guard on the fixture was not taken, because after S126 no commit's constants could re-derive it.
  `plants --tree` on a tree past the form before S368 names each bound that form refuses (`stage_one_bound 40759,
  stage_one_with_mopup 43123, over 32767` on S126's candidate) where it printed `no edge in [43, 65536]`; planting
  from the fixture was not taken: over the candidate's constants its eight headers still give their named outcome,
  but six of them not at the smallest value `plants.txt` states, and `accept3`'s first case cannot hold there. After
  the fast check the self-test's guard on that refusal plants constants that are not the tree's (every array the four
  bounds read zero, a king's distance between the two forms and past both) and requires each bound over named at its
  value and only those: `plants_cmd` reading S368's form, and a refusal naming `stage_one_bound` alone, both passed
  the first guard (0 failures) and now read 2 failures each on HEAD's tree and on S126's candidate. The eight edges
  equal S368's record, the headers byte for byte; green on HEAD and on S126's candidate, 2.8 s where it took 1.9;
  both gated builds 78/78 at the first pass, `test_s368_bounds` green in both after the fast check, format clean. No
  `src/` change. Two leads, not filed: a new array the closed forms read breaks the plants on the fixture;
  `random_vector`'s array list (`BOUND_ARRAYS` since the fast check) is kept by hand.
- **Unchanged since the entry below:** S126's landing is prepared and held for the owner's two rulings; S351 is
  written and reviewed and lands after it. The workstation was shut down at the owner's request and restarted at
  19:12; nothing was lost.
- **Next:** S397 (`S380_causes.py`'s `count` and `counts`), in progress in its worktree; then the tool fillers
  that follow it in the Open list.

## 2026-12-05 17:06: S381 closed; S126's landing prepared and held for the owner; S351 written, held for S126

- **S381 is closed** (this commit). `tools/gate_extra.sh` now unsets `OUT` once `outdir` is read, as it unsets
  `STAGES` (S225), so `OUT=<dir> tools/gate_extra.sh` keeps its logs in `<dir>` and no stage inherits it. Three
  `fast` tests were refused an inherited `OUT`: `test_s152_void_anchor` (12 failures, `S152_reading.sh`) and, found
  since, `test_s380_stage` (7) and `test_s380_stage_run` (8 and a traceback), both through `S380_stage.sh`'s same
  refusal loop; each exits 0 under `env -u OUT` and in the environment the fixed script's stages see. Case 18 of
  `tests/test_gate_extra_script.sh` is the guard, seen red on the unfixed script and killing both mutants (the unset
  removed; the unset moved above the read). Both gated builds 78/78, no skip, format clean;
  `JOBS=8 STAGES=sanitize OUT=<dir> tools/gate_extra.sh` ended `GATE-EXTRA-DONE 1 stages 1170 s` with its log in
  `<dir>` (`.tuning/coord/S381/gate_extra_sanitize`), 78/78 under the sanitizers, INV-6 both 4586026 nodes. No
  `src/` change; the readers' refusals untouched. Not a `GATE-EXTRA-DONE` of all six stages: the weekly line in
  this file does not move.
- **S126's landing is prepared and held.** Its `src/` is byte for byte the measured candidate (tree `da365d56`,
  bench 4299093); with three fixture pairs `test_tuner_gradient` is green and both builds read 78/78, and the
  second tier's sanitize and clang stages are green. Two rulings are the owner's and were put on 2026-12-05: how
  the 1e-6 recurrence is answered (DEC-371 (9); the three pairs are prepared, not chosen), and whether S124's and
  S102's coverage programs' flat-column clause is scoped to their own families (a conditioned assertion).
  Nothing of it is committed.
- **S351 is written and reviewed in its worktree, and lands after S126** (DEC-371 (10)): a `position` line that
  loads no base is refused with the board untouched; every line that loads a base plays as before. It files S398.
- **Next:** S126's landing on the owner's answers, then the two drift points at its close; S351 behind it; the
  tool fillers that touch no `src/` meanwhile (S396, S397).

## 2026-12-05 13:33: S379 closed (DEC-397): nothing to phase one; S, L, K and R carried to phase three by name

- **S379 is closed** (this commit, DEC-397). Three frames: A (S152's claim, 10+0.2), B (its second control,
  30+0.6), C (S375's extension's seven anchors, 10+0.2, no draws). 1158 games sampled, 0 refused by the two
  replays. 38506 s of Stockfish and re-ask stages against 11.26 h priced, none beside a rated match. The three
  readings, the side-by-side and the (f) analysis are under `adocs/data/`. The record, every figure quoted from
  them and the running notes it rests on quoted verbatim, is in the step file. The archive
  `chesso_S379_frames_2026-12-05.tar.xz` is in the owner's folder, `sha256sum -c` OK there at 13:14:28.
- **Nothing goes to phase one.** Every H event is an adjudication dispute (A 3, B 2, C 0). The one R event, B's
  game 1380, had chesso's own score at +0, under +100. No event took class M. No reading names an event breaking
  `adocs/specs.md` or an INV, but no event was examined against either: the classifier has no such test and the
  method no such step. No step is filed; S398 is not used.
- **To phase three by name** (part IV):
  - S, unseen then seen: class share of the losses 16.1 %, 13.2 %, 17.9 % (A, B, C), plus frame A's screened-in
    draws. Its per-game indicator is 32.1 %, 20.7 %, 39.4 % in the losses against 0.0 %, 0.0 %, 1.6 % in the
    control wins.
  - L, slide: class share of the losses 28.8 %, 36.8 %, 29.9 %, plus the screened-in draws of A and B.
  - K, tablebase: frame B's screened-in draws, 8.
  - R under +100: frame B, one screened-in draw.
  - The deeper search (chesso at 4M and 64M nodes) removed 74.5 / 68.8 / 62.8 % of S's cost and 47.6 / 44.4 /
    54.8 % of L's. K and R have no share: the method's re-ask asks S, V and L only (DEC-397 (3)).
- **To noise:**
  - U in every frame's losses and in the draws of A and B; H's adjudication disputes in the losses of A and B;
    V in every frame's losses.
  - K in frame A's draws and in frame B's losses; it goes to phase three in frame B's draws.
  - S in frame B's draws; it goes to phase three in every frame's losses and in frame A's draws.
  - T: no event in any frame.
- **O is over a quarter of every frame** (losses 42.7 %, 39.7 %, 41.6 %). The readings say the categories do not
  describe those events, as (f) has them say. Part IV carries frame A's count beside S, as a count and not a
  class: 60 of 103 meet S's first condition outside its window (DEC-397 (1), (2)).
- **Next:** S126's landing on the owner's answer, then DEC-258 (3)'s and S374's drift points at its close; then
  part II's fillers and the release's steps.

## 2026-12-05 13:02: S126's SPRT read H1; S380 closed (DEC-396), S397 filed; S379's machine work done

- **S126's one SPRT read H1 in 22 minutes** (11:22 to 11:44): `cand-162777c+7e7549ac4688` against `ref-162777c`,
  8+0.08, Hash 16, `noob_3moves.epd`, `{0, 5}`: Elo 81.53 +/- 19.41, nElo 109.03 +/- 25.00, LLR 2.96; 742 games,
  W 309 L 138 D 295, no forfeit. **Not landed yet:** the landing waits on the owner's answer to the 1e-6
  recurrence of `test_tuner_gradient` (DEC-371 (9); the question is in S126's step file and was put on 2026-12-05
  11:50); its implementer prepares the rebased tree, the verdict's record and what S126 owes meanwhile.
- **S380 is closed** (this commit, DEC-396). O valued 18553 positions; E1 played 6400 games for the nine and the
  seven; E2 played 4020. Each census STANDS and E3 was not triggered: 10420 new games, 9.82 hours of stages
  against 9.04 / 10.22 / 11.47 priced. The count: 48 verdict lines, at most 2.35 expected "shown" by chance, no
  correction for multiplicity. The six readings and the ledger's copy are under `adocs/data/`; the record, every
  verdict line quoted, is in the step file; the archive `chesso_S380_runs_2026-12-05.tar.xz` is in the owner's
  folder, checked there.
- **What S380 reads**, line by line and no more: the disagreement is beyond sampling at both controls on both
  sets (C6); re-anchoring on the anchors' ratings measured here removes it at 10+0.2 (C1c, "shown to remove",
  nine and sixteen); E2's three conditions, the adjudication, the book and the scale read "not shown"; the seven
  disagree among themselves (C3a, "shown"); Leorik 2.1's and 2.4's offsets persist on the second control.
- **Disclosed in S380's record:** the driver's `read` verb ended at status 127 at every game stage and the
  readers were run by hand with the same arguments; and at `e1-nine` the coordinator's launch line made the first
  census watcher log against the wrong process, corrected 84 s after the first game (24.25 s covered by neither
  census file; the set-aside file is in the archive).
- **For the owner:** which anchors S389 plays, in the step file's section "The question put to the owner,
  2026-12-05: which anchors S389 plays"; the recommendation is A, the sixteen as S375 leaves them, 30.4 to 35.1
  hours. S389 waits on the answer.
- **S397 is filed** (filler, part II, after S396): `S380_causes.py`'s `count` and `counts` check HEAD's blobs and
  write their ledger rows.
- **S379's machine work is done:** frame C read under rule (f) (210 loss events: S 38, L 63, O 86, U 14, V 9) with
  its re-ask, and the side-by-side of the three frames written; its record is with its implementer.
- **Next:** S126's landing on the owner's answer, then DEC-258 (3)'s and S374's drift points at its close; S379's
  record; then part II's fillers and the release's steps.

## 2026-12-05 02:14: S384 closed, S396 filed; S380's timed stages start when S379's frame C losses end

- **S384 is closed:** `adocs/data/S368_bounds.py --self-test` plants its eight headers and draws its 300 random
  vectors on `5c695bf`'s constants, held as `adocs/data/S384_fixture_5c695bf.json` and bound by its sha256; the
  checks about the tree stay on the tree. Seen red first on S126's candidate, green there and on HEAD, the eight
  edges equal S368's record, eight mutants killed. An independent fast check found nothing relaxed. One of the
  three red tests S126's paste rides with (DEC-393) is thereby green once the paste is rebased on this commit.
- **S396 is filed** (filler, part II, after S381): the self-test's one surviving mutant, which predates S384
  (the model's mop-up reach without its negative side), the tree's reaches and widths now exercised by one vector
  where 300 were, and `plants` refusing a refit's tree without saying why.
- **The machine:** S379's frame C losses stage ends about 03:00; then S380's `e1-nine`, `e1-seven`, `e2` and
  `count`, about 8.1 hours, and S126's SPRT directly after. No agent, no compile and no commit from the first
  launch until the SPRT has started, and none during it.

## 2026-12-05 01:43: S380's driver is fixed after two failed launches (DEC-395); S379's frame C is being scored

- **Two launches of S380's stages failed on 2026-12-04 and played nothing**, both from a path read relative
  after `S380_stage.sh`'s `cd` into its output directory: `run o` (a relative price file; relaunched absolute,
  done at 17:58, read, `adocs/data/S380_o.txt`, not yet committed) and `run e1-nine` (an empty engine command
  from `row_of`; the hub Leorik 2.1 recorded void at 18:01:01). The owner then powered the machine off; it is up
  again since 01:02 today and nothing was lost.
- **The fix** (this commit): every path made absolute against the tree's root at entry, every engine command
  checked executable before its launch is written, tests first and seen red; an audit of every stage and verb
  found no third path of the class, and an independent fast check found nothing that blocks a launch.
- **DEC-395:** the void stays counted as Leorik 2.1's one void (the method as written), so that hub has one
  launch left and a second void records E1 for the nine as "not separated"; `cmd_o_read`'s unclosed ledger line
  is fixed inside S380 after `count`, since a change to `S380_causes.py` before it would have O played again.
- **On the machine now:** S379's frame C (S375's extension at 10+0.2): census, sample and price done, its
  losses stage running since 01:08 (19375 positions); wins, confirmation and the re-ask follow S126's SPRT.
- **Next, in this order:** S380's `e1-nine`, `e1-seven`, `e2` and `count` from
  `.tuning/coord/S380/stage_commands_v2.sh` (about 8 hours, the machine alone, no agent and no commit while a
  stage plays), then S126's one SPRT (12 to 20 hours, the same rule). The times of the sections below ("tonight",
  "from the morning of 2026-12-05") are a night late.

## 2026-12-04 16:04: the plan is restructured for the close of phase one (DEC-394); the release's steps S385 to S392 and three fillers filed

- **`plan.md` is rewritten for the close** on the owner's rulings of today (DEC-392), as DEC-394 records the triage
  applied after an independent fast check of the first draft. The Open list is in five parts, 54 entries numbered
  through: **I in progress** (S126, S384, S374 on an H1 of S126 only, S379, S380), **II finished in phase one** (26
  fillers and defects: every DEC-171 filler closes inside the phase, S393, S394 and S395 among them), **III the
  release's own steps** (S385 provenance audit, S386 code clean-up, S387 version stamp 1.0.0, S388 final second tier
  and mutation pass, S366 moved in, S389 release gauntlet **on an H1 of S126 only**, S390 notes at the top of
  `MANUAL.md`, S391 the phase's record, S392 the cut), **IV carried out of phase one by name** (12 step files: S127
  behind the first shipped net with its phase not ruled, and S129, S032, S030, S102, S266, S133, S025, S265, S311 to
  S313 to phase three; 32 named items without a step file in eleven bullets), with seven entries under "Dropped by
  decision", and **V phase two, not started** (S029, S360). No reserve section is left. The header, "Where chesso
  stands" and "What this costs" are re-derived to today, from the ledger at 68 rows, the last S369 (`b5948dd`).
- **Filed with it:** S393 (`setoption name Hash` that cannot be allocated in full is reported over UCI, a DEC-171 (b)
  defect), S394 (the tuner fixture's thin-margin goldens re-derived by script and `test_tuner_box.sh`'s `tail -n 37`
  replaced by the layout's offsets), S395 (`datagen`, `feature_audit` and `margin_census` refuse a number they cannot
  read whole). `go mate N` is classed a missing feature, deferred by DEC-394 with DEC-138's interface items.
- **Rules of the close the list carries:** no `src/` change lands between S126's REF commit and its close; the
  harness batch (S371, S377, S361, S356, S363, S355, S372) lands after S380's games, S126's SPRT and S374's points
  where taken, nothing is played between its first change and its **one** 1000-game A/A (bisected by change if it
  fails), and each step editing `rating.sh` shows its argument list byte-identical or a rated smoke is read before
  S389 (amends DEC-385 (6) and DEC-389's consequences); the drift points are taken on an H1 of S126 only; no speed
  change lands in phase one (it is decided by SPRT and on H0 would force the release gauntlet); S389 plays the plain
  Release build DEC-389 was read on, and S390 says so beside S366's speed ratio for the shipped binaries; the corpus
  regeneration is carried to phase three (amends DEC-387 (1)).
- **The path to the version, machine-hours low / middle / high:** on an H1 of S126 **64.9 / 81.5 / 102.0**; on H0 or
  no verdict **36.6 / 52.7 / 77.2**; on H0 then an H1 at 32+0.32 **77.5 / 94.1 / 114.6**. Shared by every path 32.8 /
  48.9 / 64.6, of which S388's mutation pass (265 mutants) is 12.9 to 17.7 h. The release gauntlet is 30.4 / 30.8 /
  35.0 h on sixteen anchors.
- **Step files amended** (dated sections, headers unchanged): S127 (behind the first shipped net, no phase), S129
  (carried, and why), S345 (what its answers now decide), S365 (its report goes to S395), S366 (moved into part III).
  **Next free step id: S396.** Next free decision id after DEC-394: DEC-395.
- **Still the owner's** (DEC-394 (9), each in DEC-265's form there): the wording of `AGENTS.md`'s DATA rule for the
  trimmer's third block; `--no-tests=error` in `AGENTS.md`'s TESTS command; the weekly Debug list (DEC-167 (2));
  and, each at its own time, the trainer and its dependency (phase two), DEC-371 (9)'s ruling on an H1 of S126,
  S389's anchors on S380's recommendation and the anchors' harness warnings, the drift pin if S374's near point
  passes, a stopping rule if S373 finds one, the bishop-and-knight term with S129, a third party's terms S385 finds
  doubtful, and the transition at S392.
- **Next for the plan:** S380's stages tonight and S126's SPRT from the morning of 2026-12-05, each with the
  machine alone and no agent working (their load readings void a run otherwise); after them, in list order, the
  entries that own no run, part II's `src/` fillers written in worktrees and landed only after S126 closes
  (DEC-260).

## 2026-12-04 15:50: S126's SPRT is pre-registered (DEC-393); this commit is its reference

- **S126:** the reference of the one `{0, 5}` SPRT at 8+0.08 is the commit that carries this entry; the candidate
  is T0's paste, staged and uncommitted in `chesso-s126r` (bench 4299093). `adocs/data/S126_sprt.sh` holds the
  pre-registration with nothing left to fill. Three tests are red on the pasted tree and ride (DEC-393): the 1e-6
  recurrence of `test_tuner_gradient`, the owner's on an H1 alone (DEC-371 (9)); the threats plant's time at its
  new budget; `test_s368_bounds`' self-test, now step S384. The ply-2 guard was re-picked and kills its mutant
  again; the mutation pass's second phase killed all six. **The run starts on the morning of 2026-12-05, after
  S380's stages, the machine alone, 12 to 20 hours.**
- **Owed before an H1 lands:** S384, a coverage-rows program for one flat column, the threats plant made green,
  the owner's ruling on the 1e-6, the fast check over the paste's diff.
- **Tonight:** S380's Stockfish stage and three timed stages, about 10 hours, nothing else on the machine.
- **The plan's restructure for the close** (DEC-392) is drafted and reviewed once; it lands as the next plan change.

## 2026-12-04 14:51: the owner rules the close-out's scope (DEC-392); S126's candidate is pasted in its worktree

- **The owner took every recommended answer** to the close-out's questions: S126 alone for strength, S127 behind
  the first network, a release gauntlet on an H1; S345 now and the tablebase prober in phase three; a code-only
  clean-up; version 1.0.0 with the agent's local annotated tag and notes at the top of `MANUAL.md`; experiments
  and parallel search in phase three. The clean-up after finished work stays a rule whatever the disk holds: the
  refused candidates' binaries stay, the two reserve worktrees lost their build directories only. 73 GB is free.
- **Next for the plan:** its restructure for the close on these answers, with the release's steps filed.
- **S126:** T0 is pasted in `chesso-s126r`, uncommitted: bench 4586026 -> 4299093, `verify_fit.py` 1214 of 1214,
  every golden by its script, the mate guards holding, the Debug self-play clean; `gate_extra.sh` runs there. Three
  tests are red on the pasted tree and none touches play: `test_tuner_gradient` (the 1e-6 recurrence, the owner's
  on an H1 by DEC-371 (9)), the threats plant's budget (raised to its smallest measured green) and
  `test_s368_bounds`' self-test (a step of its own). The pre-registration is committed today; S380's stages take
  the night; the SPRT starts on the morning of 2026-12-05.
- **S379:** frame B's losses are scored (21509 positions); its draws are being scored.

## 2026-12-04 12:38: S379's frame A is read with no addition, and rule (f) is decided: no category is added

- **S379, frame A** (the claim's games at 10+0.2; 236 sampled losses, 120 screened-in draws, 40 audit draws, 60
  control wins; 60347 positions at a million nodes, 614 confirmed at ten million; no game refused): loss events
  **S 48 (16.1 % weighted), L 58 (28.8 %), U 18, V 6, H 3, O 103 (42.7 %)**; no B, R, T, K or M. S is above the
  control wins by +32.1 points [22.8, 40.2] and goes to phase three as a class; L goes there by count. Of the 72
  events in screened-in draws O is 57 and V is above the control by +44.2 points. The audit puts the won draws the
  screen left at 94 [36, 224] of the frame's 1009 screened-out draws.
- **Rule (f), decided once, with this entry: `f-none`.** Every O event is a confirmed single error that fails S. 60
  of the 103 loss events in O meet S's first condition (the engine's own score 200 or more above the oracle's value
  after the move) and fail its second (the own score falling 150 within two moves): it falls at the third move in
  16, by the fifth in 34, later in 26. That mechanism is S's own, outside S's window; rule (f) never moves a
  threshold, and no predicate over the events file's fields states it. The count is reported beside the reading.
- **Next:** the re-ask of the engine on A's S, V and L positions (running), A's final reading under the (f) commit,
  then frame B's stages (30+0.6), the same lines.

## 2026-12-04 12:03: S126's selection chose T0 and its guard passed; S380's zero-cost reading is taken

- **S126, `select`** (11:37, from main at `fbae561`): T0, the fit as designed on the filtered labels, gains
  +0.00096203 +/- 0.00009033 over HEAD on the side sample at its own K per phase bucket, T1 (`--lambda 0.5`)
  +0.00091147 +/- 0.00006824; the pair, T1 over T0, -0.00005056 +/- 0.00003594, deciding nothing. **Chosen: T0.**
- **S126, the guard** (11:48 to 11:54), the fresh sample of 12000 games read once, for T0: d +0.00157327 +/-
  0.00009970 at its own K over 11690 games (310 out by rule H), positive past 1.645 errors and within 2.58 errors of
  the fixed set's +0.00169046: **`guard: pass`**. The sample's read is recorded beside it
  (`.tuning/s126/l2/sample/reads.txt`); no other fit can be read on it.
- **The fast check of `fbae561`** found three defects in how the scripts bind a candidate to its selection and its
  guard reading (a finished fit's branch of `S126_sprt.sh` unbound and taking a ruling for the pass; the guard's
  checks following the corpus record and not the sample; the guard gate satisfied by a hand-written reading). None
  touched today's two runs, made with every default. All three are closed with this entry, red first each.
- **Next for S126:** the paste of T0 in its worktree, `verify_fit.py`, the goldens by their scripts, the mate
  guards, `gate_extra.sh`, the Debug self-play; then the pre-registration and the SPRT, from the morning of
  2026-12-05 (12 to 20 hours, the machine alone).
- **S380's zero-cost reading** (11:43 to 11:49, `adocs/data/S380_zero.txt`, not yet committed): every base figure
  reproduced first; heterogeneity beyond sampling shown at both controls on both sets; a slope of solve on list not
  shown; the book's line sampling 1 to 7 % of the between-anchor variance; Leorik 2.1's and Leorik 2.4's offsets
  persist on the second control; E3 is not triggered. Its Stockfish stage and three timed stages take the night.
- **S379:** frame A's losses and draws are scored (23906 and 30815 positions); the control wins are being scored.

## 2026-12-04 11:16: S380's scripts landed; S126's restart scripts land with DEC-391; S382 and S383 filed

- **S380's scripts are in** (`169fdec`; method commit `f243861`): 78 tests a build, none skipped, the gate run in a
  process namespace beside S379's oracle so that the stage tests ran. Its zero-cost reading and its Stockfish stage
  come next; its three timed stages take the night.
- **S126:** `select` refused in three seconds on 2026-12-04 10:39 (a parser defect of `S126_refit.sh`, two lines of
  the corpus record starting alike; fixed, red first; nothing was read). T0 and T1 pass `feasible` on the landed
  tree (stage one 29612 and 24079). Its restart scripts and records land with this entry, with the SPRT script
  amended by DEC-391 (the candidate `select` names; the reference's `src/` is S368's tree; the pre-registration's
  list). Next: clean builds, `select`, the guard on the fresh sample, then the paste with its goldens (2 to 3
  machine-hours) and the one `{0, 5}` SPRT at 8+0.08 (12 to 20 hours, the machine alone).
- **A second review pass over the proofs S368 did not touch** found two older defects, neither binding at HEAD or at
  either fit: S382 (the king-safety curve's proof counts ten attackers of a type, a loaded board can hold fifteen)
  and S383 (nothing proves `evaluate()`'s own width against the table's 16-bit field). Both fits were run through
  1.8 million aimed boards with every packed sum instrumented: no assert fired, every half far inside 32767.
- **Disk:** 1.6 GB free at 11:05; S368's worktree was removed after its blobs were checked against `5c695bf`
  (3.8 GB free). The paste's `gate_extra` needs about 2 GB of build trees in S126's worktree.

## 2026-12-04 10:40: S380 is started, its method committed; S381 filed; S368's proofs reviewed

- **S380 is in `plan_current/`**, its method committed with this entry before any game file was opened (round 7:
  its Stockfish stage also values S375's pooled run at 30+0.6, as three places of the method already said, so the
  admitted stages cost 9.0, 10.2 and 11.5 hours, low to high). Its scripts land in the next commit, gated while no
  Stockfish runs because its stage tests skip beside one.
- **S368's proofs were reviewed before the landing** (a clean reviewer, read-only, on the staged diff): sound as
  far as checked, against `load_FEN`, the 46 accumulation sites, `make_move` and `unmake_move`'s intermediate states
  and 189022 random accepted boards. Its one qualification: `adocs/data/S368_bounds.py` shares the model's premises
  (fifteen men, a king distance of seven, mop-up's domain), so its agreement with the compiler confirms the
  arithmetic and not the premises, which the review read against the code. Not audited by it: the reaches S368 did
  not touch (threats, placement, outposts, space) and king safety's assert.
- **S381 is filed** (filler, DEC-171): `tools/gate_extra.sh`'s documented `OUT=<dir>` reaches its stages.
- **On the machine:** S379's frame A draws stage since 10:03; S126's selection between T0 and T1 under the landed
  proofs since 10:40, its guard after it.

## 2026-12-04 10:27: S368 lands; the refit's room is read under the tight proofs

- **S368, landed** (the commit that carries this entry, `No functional change`): the four compile-time proofs
  that the packed evaluation cannot overflow read what a board `load_FEN` accepts can reach. At HEAD's constants `psqt_bound` 8781,
  `stage_one_bound` 18913, `stage_one_with_mopup` 18913 (13854 of 32767 spare; 2474 before), `mobility_bound`
  6353; the compiler, `S126_refit.py bounds` and `adocs/data/S368_bounds.py`'s enumeration agree. INV-6 by bench
  4586026, `search_bench.py` at 9 and 12 and the object code. `tools/gate_extra.sh` on the landing tree:
  `GATE-EXTRA-DONE 6 stages 2541 s`, the sanitizer's bench 4586026 (this is the week's `gate_extra` run).
  Found beside it, not fixed, filed as S381: `gate_extra.sh` documents `OUT=<dir>` and passes it into every stage's
  environment, where `S152_reading.sh` refuses it, so `test_s152_void_anchor` is red under any run that sets
  `OUT`.
- **For S126:** every 2026-12-01 vector holds every bound, mop-up shipped or not (main candidate 31046 and
  26505, round 1 31120 and 25005, the `--lambda 0.5` trial 24458 and 11456); T0 and T1 are read against these
  forms. King safety's packed sum (`king_safety_packed`, 24576 of 32767, untouched) is now the first bound a
  uniform growth from HEAD meets, at 1.333: a lead in S368's step file, not a step.
- **Leads S368 records and does not take:** a ninth pawn refused (stage one with mop-up 14524, a UCI-surface
  change); kings sharing the men's squares; fifteen men shared between the tables and the pawn arrays; a pawn's
  cells bounded jointly across arrays.

## 2026-12-04 08:20: S375 reads certain at both controls, and is closed

- **S375's extension at 30+0.6**, 2026-12-03 20:40 to 2026-12-04 08:11 at `43bf0c5`: `S375-CERTAIN-AT 30+0.6:
  yes`, **R 3044.32, h 14.41, R - h 3029.91 against 3000, n 16**; 4676 games in 11 h 30 m, one time forfeit
  (Altair 3.0.0 lost to chesso, overrun 453 ms, 0.15 % of its games), the census stands (the largest foreign
  accrual 8.1 CPU-s in ten minutes), no process left. **The verdict: certain** -- R - h 3023.17 at 10+0.2 and
  3029.91 at 30+0.6 (DEC-389). The interval covers less than its nominal 95 %, the set having been extended after
  the first interval missed (DEC-385 (2)). Records: `adocs/data/S375_ext_30_*`.
- **What it does not do:** phase two does not start. Phase one still needs its open points closed or moved to
  phase three by name, the code cleaned up, and the engine versioned (DEC-384).
- **S375 is closed**, its archive `chesso_S375_extension_2026-12-04.tar.xz` (66884100 bytes, sha256
  `778c2a52992d0a754853c34c2b71a77d098df4df574e8e3d7e4abde265ea4f05`) in the owner's folder.
- **On the machine:** S379's frame A oracle stages since 08:13 (Stockfish at fixed nodes, about 4.7 hours a frame,
  node-limited so a gate may run beside them). **Next:** S368 is rebased and lands, then S126's selection and
  guard; S380's method and scripts are committed and its timed stages (about 9.8 hours) take the night; S371 with
  its 1000-game A/A lands after S380's games, S377 with it.

## 2026-12-03 16:48: the extension at 10+0.2 reads yes (R - h 3023.17 over sixteen anchors); S379 is started

- **S375's extension at 10+0.2**, 12:58 to 16:46 at `955e1a3`: `S375-CERTAIN-AT 10+0.2: yes`, **R 3045.69, h 22.52,
  R - h 3023.17 against 3000, n 16**; 4676 games, no forfeit, the load census stands, no process left. The nine's
  pooled solves differ from S152's by 0.20 at most. Its record is `adocs/data/S375_ext_10_reading.txt` with the run's report,
  preflight, census verdict and forfeits beside it. **The extension at 30+0.6 is played tonight** (4676 games, about
  10 h 8 m), after S126's runs; it is the second half of the owner's bar (DEC-385).
- **S379 is in `plan_current/`**, its method committed with this entry before any game of a frame was opened. Four
  passes of an independent review (`.tuning/coord/S379/review_1.md` to `review_4.md`, outside the tree) changed the
  method and the scripts before the commit; the rulings are in the step file. Its scripts landed after it
  (`b856ce6`; the method commit is `565bce4`), its census and its Stockfish timing come next; the oracle stages take the
  slots S126 and S375 leave. Worktree `chesso-s379`.
- **S380** is being written in the worktree `chesso-s380`, nothing of it committed: its method took 22 corrections
  from its implementer and 16 from a first independent review. Its machine cost is now about 9.8 hours in five
  stages (8.7 to 10.9), where the owner was told 6.4. It opens no game file before S375's last run is read.
- **Next on the machine:** S126's guard games, T0 and T1 (DEC-387), then the extension at 30+0.6 overnight.

## 2026-12-03 12:45: seven anchors admitted for S375's extension; S370 closed; S379 and S380 filed

- **S375's ten probes, 09:08 to 12:42, every load census stands, no process left after any:** admitted **Altair
  3.0.0, Counter 3.7, Marvin 3.5.0, Topple 0.7.5, Drofa 3.1.0, Inanis 1.5.0, Bread 1.6.0**; rejected Pingu 4.0.0
  (A1: it stalled in 54 of its 400 games, the bridges in none), Amoeba 3.1 (A1: 27 games ended on an uppercase
  promotion letter it sent) and Monolith 2 (A2: two time forfeits). The two A1 rejections are the coordinator's
  rulings on voids the candidate caused, not replayed, as S152 ruled for Amoeba 3.4. Records:
  `adocs/data/S375_probe_<slug>.txt`. The manifest gains the seven rows with this commit.
- **Next on the machine:** the rebuild at this commit and its identity check, the pins, then the extension at
  10+0.2, seven pairings at 29 minutes, about 3.4 hours; the pooled reading over sixteen anchors says whether the
  interval clears 3000 at 10+0.2 (DEC-385). Then S126's guard games, T0 and T1 (DEC-387), and the extension at
  30+0.6, about ten hours, only on a pass.
- **S370 is closed:** its probe-stage check ran through to `S152-CHECK-OK` at 09:07, and the ten candidates were
  asked by the same function.
- **S379 and S380 are filed** (`plan_todo/`), the two studies the owner asked for on 2026-12-02: where the
  gauntlet's games are lost (about 12 machine-hours for both controls, every stage under four) and why the
  anchors disagree (about 6.4 machine-hours, nothing before S375's last run is read). Open entries 5 and 6.
- **S368's compile window** ran in the pause between the probes and the extension, 12:43 to 12:47, in its
  worktree: the compiler agrees with both readers in four configurations (HEAD's stage one 18913 of 32767,
  S126's first candidate 31046, where it read 41756), bench 4586026 as the parent's, node counts and best moves
  identical at depths 9 and 12, both mutants killed. Unrun and the coordinator's at its landing, after S375's
  last run: the fast suite in both builds, the gate, the sanitizer stage, the fast check.
- **`specs.md`**: a rated run now costs 7.3 to 8.2 hours at 10+0.2 over sixteen anchors.

## 2026-12-03 09:00: S375's smoke passed and ten candidates are at their probes; S368 is started

- **S375's smoke:** the pooled reader on S152's own nine returns R 3034.87, h 37.32 with every difference +0.00; a
  rebuilt binary differs from the claim's preserved one in 27 bytes, all inside its stamp and build id; both
  refusals appear. **Installed and smoked clean (8 games each): Altair 3.0.0, Counter 3.7, Marvin 3.5.0 (no book
  file), Topple 0.7.5, Drofa 3.1.0, Pingu 4.0.0, Inanis 1.5.0, Amoeba 3.1, Bread 1.6.0, Monolith 2 (no book
  file). Refused at the build, not repaired: Halogen 8.1, Mr Bob 1.0.0.** The probes are launched one at a time
  from `.tuning/coord/S375/probe_commands.sh` (one block each: `check probe`, `probe`, the watcher, `banner`,
  then `read probe` into `adocs/data/S375_probe_<slug>.txt`), about 20 minutes each. Then the manifest's commit
  (`.tuning/coord/S375/make_manifest_diff.py`), the rebuild, the pins, the extension at 10+0.2.
- **No request of S375 names the project:** the probe stage fetches the day's list once by plain curl; the
  extension reads the claim's saved page.
- **S368** is in `plan_current/` (worktree `chesso-s368`), written with no compile until the machine is free.
- **S126**'s second hand-back: the guard's seed change, the guard and selection stages on the filtered labels
  and the K-per-phase option are written (`.tuning/coord/S126/S126_restart_2.diff`, `k_per_phase/`), unbuilt.
  DEC-388 corrects four statements of DEC-387 and reserves the second guard sample's seeds.
- **S370's leftover check** ran at 09:07 and passed (the entry above).

## 2026-12-03 08:34: S126's restart is ruled (DEC-387); mop-up left the evaluation 474 of 32767 to spare

- **S126** restarted in the worktree `chesso-s126r` (branch `s126r`, at `f75e546`). Done there: the filter (4902
  games, 3.58 % of rows, leave; the corpus is a new file under `.tuning/s126/l2/`), the audit (rank 1084, nullity
  47, unchanged), K 1.3083. Found: mop-up's shipped weights take 2364 of stage one's 32767, HEAD reads 30293, and
  the 2026-12-01 trial at `--lambda 0.5` reads 34634 with mop-up in: both planned trials are expected past the
  room. DEC-387 fixes the order: fresh guard games (1 h 45 m), T0, T1, then S368's tightened proofs, then K per
  phase, then a constraint. Its diff so far: `.tuning/coord/S126/S126_restart_1.diff` (sha256 `34026720...`).
  The agent now writes the guard's seed change, the L2 guard reading, the `select` stage and the K-per-phase
  option, no compile. **Machine runs: the first free slot after S375's pooled reading at 10+0.2.**
- **S368** is now in front of S126's choice of a candidate; it changes `src/` (proofs only), so it is written in a
  worktree and lands after S375's last run, like everything of S126 that touches `src/`.

## 2026-12-03 08:26: S376 is closed; S375 is no longer paused: its smoke, installs and probes are next

- **S376** (`2026-12-03_claim-F02`): the load census is read only for the run it covers. Before every launch, as
  before, the orphan check prints nothing; after `launched` is written, `grep '^run pids' "$OUT/preflight.txt"`
  must list the process id given to the watcher, or the run is stopped then and not read hours later.
- **S375** is in progress: the smoke (its step file's five commands), the installs (a compile), twelve probes one
  at a time, the manifest's commit, the pins, the extension at 10+0.2, the pooled reading, 30+0.6 only on a pass.
- **S370** closes when its probe-stage check has run to `S152-CHECK-OK` with the day's list cached.
- The worktree `chesso-s370` has served S370, S371's writing and S376; it is removed after its blobs are checked
  (S371's unrun change is saved under `.tuning/coord/S371/`).

## 2026-12-03 08:06: S375 is started and paused by S376; S370's code is in

- **S370** (`42378ca`): `rating.sh` and the probe stage ask an engine its name only after it has answered `uci`.
  Red on the old script, green, the fastchess argument list byte-identical in both modes (no A/A owed); the nine
  anchors answer the new form with their manifest names; Asymptote 0.8 and Daydreamer 2.0.0-pre2 now answer. It
  stays in `plan_current/` until its probe-stage check has run to `S152-CHECK-OK` with the day's list cached (the
  check ran to the list step and stopped there: the implementer fetched nothing). Draft stamp:
  `.tuning/coord/S370/post_commit.md`.
- **S375** is in `plan_current/`, `paused_by: S376`: its scripts (`adocs/data/S375_*`) and its test's registration
  are in the tree. No game of it before S376 lands.
- **S376** is in `plan_current/`: written and tested in the worktree `chesso-s370` (`.tuning/coord/S376/`), it
  lands next, on S375's reading script.
- **S126** restarted with a fresh agent in the worktree `chesso-s126r`; its first hand-back is the verification
  of the rulings before any fit.

## 2026-12-03 07:36: S152 is closed: the claim is met by its rule and not certain by the owner's bar; S375 decides

- **The record.** The claim, 10+0.2, 2026-12-02: R 3034.87 over nine anchors, h 37.32, interval 2997.55 to 3072.19,
  spread 140.9: **met by DEC-258 (1); not certain by DEC-385.** The second control, 30+0.6, read 2026-12-03 06:58:
  R 3043.94, h 26.53, interval 3017.41 to 3070.48, spread 119.9, one anchor's single loss on time; paired second
  minus claim +9.08 +/- 23.57. Both load censuses stand. `adocs/plan_done/S152_rating_checkpoint_after_search_block.md`,
  `adocs/data/S152_gauntlet_*` and `S152_second_*`; the archive is `chesso_S152_claim_2026-12-03.tar.xz` in the
  owner's folder (57 MB, sha256 `1e6b69eb...`). Nothing was deleted from `.tuning/`.
- **Reviewed before it was recorded** (`adocs/audit/2026-12-03_claim.md`, the owner's request): the claim stands as
  DEC-258 (1) defines it, every input re-derived. Five findings, none high: F01, F04 and F05 were faults of the
  uncommitted draft and are closed by the record (DEC-386 (7)); F02, the census never checks it covers its run, is
  S376; F03, the resign rule the scripts state is not the one fastchess implements (9 of 12024 games, results
  unaffected), is S377.
- **Decisions recorded:** DEC-384 (the owner: three phases; phase one is closed and versioned before the network),
  DEC-385 (the owner: certain means the whole interval at or above 3000 at both controls; the extension, taken
  once, and that an interval read after such a look covers less than its nominal 95 %), DEC-386 (the record's
  rulings and the review's homes). `CLAUDE.md`'s section on the phases is rewritten to the three, shown to the owner.
- **Next on the machine, in this order:** S370 (tested: red on the old script, green, the fastchess argument list
  byte-identical, so no A/A is owed; diff `.tuning/coord/S370/S370.diff`, sha256 `eb13524d...`), S375's
  preparation into the tree (its scripts under `adocs/data/` and `.tuning/coord/S375/tracked_edits.diff`), S376
  on top of both (written and tested in the worktree `chesso-s370`: `.tuning/coord/S376/S376.diff`, sha256
  `3d8175b3...`, and `S375_reading.diff`, sha256 `1df1ffec...`), S375's smoke, the installs (a compile), twelve
  probes one at a time
  (about 4 h 10 m), the manifest's commit, the pins, the extension at 10+0.2 (29 minutes a pairing), the pooled
  reading, and 30+0.6 only on a pass (1.44 h a pairing). Before every launch the orphan check prints nothing.
  **Nothing in `src/`, `cmake/` or `CMakeLists.txt` changes before S375's last run** (DEC-385 (4), (6)).
- **Beside it, agents only:** S126 restarts with a fresh agent on `.tuning/coord/S126/resume_brief_2026-12-03.md`
  (the filter branch; its rulings r1 to r6 are recorded before any fit; its machine runs go behind S375's). S371
  (written, unrun: `.tuning/coord/S371/S371.diff` and `.tuning/coord/S371/files/RESTORE.txt`), S377 and S378
  (`tools/spsa_driver.py` leaving engines behind, filed today) land after S375's last run, S371 with a 1000-game
  A/A.
- **With the owner on 2026-12-03, answered on 2026-12-04 by DEC-392 except the trainer and the wordings:** six questions on the close-out's scope, put on 2026-12-02 22:58 (strength work
  in the release; what follows a reading that is not certain; the endings still drawn; the clean-up's scope; the
  version's number and tag; the experiment phase and parallel search), from the triage of 77 open items in
  `.tuning/coord/closeout/triage.md`; the trainer and its dependency (phase two); the wording of `AGENTS.md`'s DATA
  rule for the trimmer's third block (`.tuning/coord/S152/record/agents_md_wording.txt`); `--no-tests=error` in
  `AGENTS.md`; the weekly Debug list; the refused candidates' binaries under `/home/max/ws/engines/`.
- **To file as steps when the plan is restructured for the close-out:** where the gauntlet's games are lost (tools
  only); why the anchors disagree, the differing conditions of F05 included; the provenance audit (no decision
  covers `tests/doctest`, `tests/third_party/nlohmann`, `UCI.txt`); the version stamp, the release's gauntlet, the clean-up pass, the release notes, the phase's record and the cut.
  `MANUAL.md`'s known-bugs list says futility pruning, razoring and singular extensions are absent, which is false;
  `specs.md` and `DEV_MANUAL.md` still say "S220 measures the trend"; both are the clean-up's.
- **Worktrees:** `chesso-s152` is S152's own and is removed at this close (its trimmer change is in the main tree,
  blobs verified); `chesso-s370` holds S370 staged and S376 unstaged; `chesso-s102p1` and `chesso-s102p1b` stay.
- **Disk:** 7.5 GB free, 99 %. The owner frees space; archived and verified runs leave the working disk only after
  S358's pass, the list shown first (DEC-386 (6)).

## 2026-12-02 21:05: the owner's rulings after the claim's reading (recorded as DEC-384 and DEC-385)

- **The network waits.** "We will start with the network once the elo is certain." Asked what certain means, the
  owner answered: **"Interval above 3000 at both time controls"**: the whole 95 % interval (R - h, h as DEC-369 (1))
  at or above 3000 at 10+0.2 and at 30+0.6. Today's reading at 10+0.2 is 2997.5 to 3072.2. This replaces DEC-258 (1)'s
  point estimate as what closes the rating goal; the pre-registered claim stays recorded as read.
- **More anchors.** "We need to download new engines in order to evaluate better the elo." A new step extends the
  anchor set; the release is rated again on the whole set at both controls.
- **The phases, redefined (DEC-014's transition, the owner's).** "Phase one is without network. Once we are done with
  3000 Elo I think phase one is done, we will version the engine. Then we can start with phase two that include the
  network, all the unfinished features or open points will be carried from phase 1 to phase 3 and reevaluated once
  done with phase two." Phase one is closed "in a reasonable manner": "we don't blindly stop developing once at elo
  3000 ... close all open points, complete all not completed features. Complete anything that is worth to complete
  right now, clean up the code, move all other points that does not make sense to close now to phase 3."
- **Disk.** The owner frees space themselves; and finished runs that are archived and verified may leave the working
  disk ("be careful not deleting things that are useful"): S358 first, the list shown before anything goes.
- **Three investigations, each answered YES:** an independent adversarial review of the claim before it is recorded;
  a tool-driven study of where the gauntlet's games are lost; why the anchors disagree (after the second control).
- **Not answered, still the owner's:** the trainer and its dependency (phase two's first question).
- **The coordinator's readings, flagged for the owner:** the experiment phase of the original plan sits after the
  carried-over points, inside or behind phase three; the new anchors are played against today's engine first at
  10+0.2 and at 30+0.6 only if the first interval clears 3000 (both are needed for the bar); the versioned release
  gets its own full gauntlet at both controls.

## 2026-12-02 18:01: the claim read R 3034.87 over nine anchors at 10+0.2, the mark is met; the second control plays

- **The reading (census first, `S152-LOAD: STANDS`):** R 3034.87, h 37.32, spread 140.9, 6012 games of `0178dd8`
  (bench 4586026), 668 a pairing, launched 13:36:16, read 17:55. By DEC-258 (1) the mark is met; it is recorded as
  met in the record's commit, after the second control. Solves: Blunder 7.1.0 2981.1, Leorik 2.1 2952.1, Blunder
  8.5.5 3083.5, Nawito 22.07 3040.9, Leorik 2.4 3093.0, Puffin 5.0 3036.9, Weiss 1.1 3045.9, FabChess 1.16 3079.9,
  Stash v30.0 3000.5. The read's output is `.tuning/coord/S152/read_gauntlet.txt` until the record lands.
- **On the machine:** the second control at 30+0.6, launched 17:56:10 (wrapper PID 3805723, console
  `.tuning/s152_second.console`, directory `.tuning/s152_second_20261202_175610`), 12.3 to 13.9 hours, expected end
  06:15 to 07:50 on 2026-12-03. `.tuning/coord/NO_COMPILE` is up. **No build, no suite and no commit until it has
  been read** (`adocs/data/S152_reading.sh read second <dir> .tuning/s152_second.console .tuning/s152_second.census`,
  census first; the orphan `ps` check before it). Another load above the census limits voids it.
- **If the machine stops before it ends:** the second control does not resume; it restarts from zero with
  `adocs/data/S152_reading.sh second .tuning/s152_gauntlet_20261202_133616` after `check second` and the orphan
  check. The claim's reading stands either way.
- **Uncommitted in the tree, on purpose:** this entry, S152's step file findings and the claim's data files under
  `adocs/data/S152_gauntlet_*` (an agent's draft of the record, written while the second control plays).
- **The owner's, asked on 2026-12-02 at the reading and open until answered by name:** the phase transition
  (DEC-014), un-parking the network (DEC-179), the trainer and its dependency (DEPS); the choices are in
  `adocs/past_the_mark_proposal.md` section 7. **Nothing of the network starts before an answer that names it
  (DEC-378).** S126 follows S152 whatever the answers are (DEC-382 (4)).

## 2026-12-02 13:10: S152's anchors are set at nine; the claim is launched after this commit

- **The set (DEC-383):** the six incumbents plus Nawito 22.07 (2743 on the list), Puffin 5.0 (2978) and FabChess 1.16
  (3053); Stash v21.0 out. Each new anchor passed a 400-game probe against Leorik 2.4 and Weiss 1.1 without this
  engine in it: Nawito solved 2753.3, Puffin 3001.5, FabChess 3030.4, no game lost on time, one thread each
  (`adocs/data/S152_probe_*.txt`).
- **Refused, each by the rule as written:** Asymptote 0.8 and Daydreamer (exit on a `quit` sent with `uci`),
  MinkoChess 1.3 (twelve threads by default): that slot, near 2941, is empty. Protector 1.9.0 and Invictus r382 do not
  build. Amoeba 3.4 voided its probe on thirteen promotions sent uppercase. Supernova 2.4 voided its probe on
  disconnects.
- **Found on the way and fixed before any game of the claim:** the probe's thread sampler raced its marker
  (`f405c31`); Supernova's voided probe left ten engines running at full speed after fastchess died on a signal
  (ended by hand; a pre-launch `ps` check is now in the pre-registration; S371 files the real fix); the claim's reader
  never counted a finished run's games and now refuses unless every pairing holds twice the rounds (a test, red
  first); two anchors over the forfeit rate were read as one name and would have voided a run the rule reads
  (the commit's fast check; both scripts split the line now, `test_s152_void_anchor`).
- **Filed:** S370 (`identify()` asks in the form `TOOLCHAIN.md` warns about) and S371 (runs reap their engines), both
  fillers, not before S152's last run.
- **Next on the machine:** the claim at 10+0.2, 6012 games, 4.1 to 4.6 hours, `.tuning/coord/NO_COMPILE` up and no
  commit until the second control ends; its reading, census first; then the second control at 30+0.6, 12.3 to 13.9
  hours, overnight. Another load on the machine above the census limits (120 CPU-s in ten minutes) voids a run.
- **The binaries of the refused candidates** stay under `/home/max/ws/engines/`; removing them is the owner's.

## 2026-12-02 10:33: S152, the claim, is on the machine next (DEC-382); its preparation is in

- **Order (DEC-382):** S152 now, on HEAD with mop-up (`b5948dd`, bench 4586026); S126 behind it on DEC-381 (4)'s
  labels; S127 after. Decided 2026-12-01 while S369's match played, recorded today with the preparation.
- **S152 is in `plan_current/`.** Its preparation landed unrun (no compile was allowed while the match played):
  `adocs/data/S152_reading.sh` (stages `check`, `probe`, `gauntlet`, `second`, `read`, `banner`), the load census,
  the probe reader, the claim's reader, the void-anchor hand solve, the selection rule and its candidates.
- **Anchors (DEC-377 (3), DEC-382 (2) and (6), the coordinator's on delegation):** Stash v21.0 leaves; the
  candidates by the selection rule are Supernova 2.4 near 2700, Asymptote 0.8, Amoeba 3.4 and Protector 1.9.0 near
  the mark, two reserves a slot, fetched and not yet built under `.tuning/coord/S152/anchors/`. Each is admitted
  by a probe that does not contain this engine: 400 games against Leorik 2.4 and Weiss 1.1, about 21 minutes, clean,
  no time loss, one thread and Hash 128 honoured, within 100 of its own list rating.
- **Fixed before any number (DEC-382 (7)):** the load census and its limits (120 CPU-s per 10 minutes, 240 CPU-s per
  run-hour, from an hour's baseline under S369's match), read before anything showing R is opened; the reading
  stands for its engine, pass or miss; a re-measurement only on an engine with a new H1, read alone.
- **Next, in order:** build the four candidates and smoke the scripts (`S152_gauntlet_solve.sh` must reproduce
  S267's six solves); four probes; the manifest commit and the pins; the claim at 10+0.2, about 4.5 hours at ten
  anchors, `.tuning/coord/NO_COMPILE` up and no commit until the second control ends; the second control at 30+0.6,
  10 to 15 hours, overnight.
- **On R >= 3000:** the mark is recorded as met and the phase question goes to the owner with
  `adocs/past_the_mark_proposal.md`. Nothing of the network starts before the owner rules (DEC-378).
- **Ledger regenerated** with S369's H1: 68 verdicts.
- **Cost rows in `plan.md` are not re-derived** for the order or for ten anchors (its own rule: a reorder and a
  price that moves in a step file do not re-derive them); S152's step file carries the estimates.

## 2026-12-02 10:17: S369 read H1 and mop-up ships; S126 is no longer paused

- **The verdict.** The pre-registered `{-5, 0}` non-regression SPRT at 8+0.08 read **H1**: Elo +0.78 +/- 3.30, nElo
  +1.14 +/- 4.85, LLR 2.97 over 19696 games in 9 h 16 m, 0 forfeits; DEC-363's bins `STANDS` (one LOW bin, the last
  partial one, 73 games, both sides about -3 %). A zero in adjudicated play, as part A's `{0, 5}` read; the harness
  resigns most of these endings first, so the run could show a loss and not the gain.
- **What ships** (DEC-381 (2)): S124's mop-up at P1's weights, `mopup_mg {96, 149, 0}`, `mopup_eg {15, 13, 6}`, the
  scale cells at F; bench 4707943 -> 4586026. Conversion at 100000 nodes with no adjudication 759 -> 862 of 984
  (KRvK 157 -> 199/200, KBBvK 102 -> 126/126, KBNvK 22 -> 63/184). `test_conversion` is the guard; MU01 killed.
- **A measured trade, in the step's findings:** with mop-up on, the KRvK cell of `test_mate_pv` announces its mate
  later (first mate iteration at 286901 nodes where `97d86ff` had one at 107648), the same move played.
- **Five incomplete mating PVs in the run's log, all the candidate's:** DEC-122's short-line class, none shorter
  than the oracle's distance; base rate over 14 earlier runs 0.57 per 10000 side-games
  (`adocs/data/S369_sprt_mate_pvs.txt`). No defect.
- **Second tier on the landing tree, 2026-12-02:** `tools/gate_extra.sh` debug, sanitize, perft, clang and citations
  ok; its prose stage was red on `plan.md`'s S367 sentence, red at `86526f3` too, fixed in the landing commit. Debug
  self-play 8 games, 0 `Assertion`. **This is the week's `gate_extra` run.**
- **Ruled by the coordinator:** S369's S170 grid is not added to `test_mate_carry`'s `--ceilings` command; it equals
  part A's grid cell for cell and moves no ceiling.
- **S126** resumes on DEC-381 (4)'s labels: mop-up shipped, so the corpus is regenerated by the engine that converts
  when the disk allows (S122's recipe, about 20 h and 12.5 GB; S358's archive pass first, 6 GB free now), and
  filtered until then.
- **`../chesso-s369`** goes after its blob check; it holds about 1.8 GB of second-tier builds.
- **Waiting on the owner, none blocking:** `--no-tests=error` in `AGENTS.md`'s quoted TESTS command; the weekly Debug
  list (DEC-167 (2)); the claim (S152) played before the refit, which the coordinator does next unless told otherwise.

## 2026-12-01 22:30: the refit is paused by a defect: the engine draws won elementary endings; S369 fixes it first

**Nothing was pasted and no SPRT of the refit was played.** In the order it happened this evening:
- **The fitted candidate cannot be built** (DEC-380): three compile-time overflow proofs fail on it (`stage_one_bound`
  41756 and the mobility sum 52039 against 32767). The fit stage now runs the engine's own proofs on a candidate
  (`adocs/data/S126_refit.sh feasible`) and stops on a failure. A trial at `--lambda 0.5` passes them with 497 to
  spare; S368 is filed to tighten the proofs soundly (18913 where the source proves 27929 at HEAD), no play-time
  code moved.
- **The labels** (phase 5, DEC-381): at 100000 nodes a move with no adjudication the engine draws rook against bare
  king in 27 to 30 % of games, two bishops in 22 to 27 %; 2.7 % of all self-play games reach a tablebase win and are
  drawn. The harness's own adjudication would score 3.68 % of the corpus's games differently, and **about 40 % of
  the refit's gain on fresh games sat on those games.**
- **DEC-381: a defect under the BUGS rule. S369 is S126's blocker**: mop-up on at S124's own fitted weights behind a
  guard test, conversion measured with and without, and one `{-5, 0}` non-regression SPRT; **DEC-365 is reopened
  and decided by that run.** S126 resumes on labels filtered (games the harness's rule would rescore dropped) or,
  if mop-up ships and the disk allows, on a corpus regenerated by the engine that converts. A tablebase's results
  are not used as labels.
- **In `../chesso-s369`** an agent prepares the change and its SPRT; the coordinator launches the match, with
  `.tuning/coord/NO_COMPILE` up while it plays. `../chesso-s126p` and `../chesso-s126l` hold phases 4 and 5 as
  landed and go after blob checks.
- **Trials, for the record:** `.tuning/s126/trial_lambda_half/` (done, feasible, gain on the fixed set +0.001756);
  `.tuning/s126/trial_lambda_quarter/` was stopped by the coordinator at epoch 6100 and is read nowhere.
- **S362 is in** (the gate held by its own test; 35 planted cuts killed; the block checked field by field). Two questions
  from it wait on the owner: `--no-tests=error` in `AGENTS.md`'s quoted TESTS command, and whether the weekly Debug
  list (DEC-167 (2)) gains the nine cheap move-making tests.

## 2026-12-01 20:50: S126's two stops are answered (DEC-379); the candidate is pasted next and played as fitted

**Phase 3 read both stops by measurement, and both of the coordinator's first readings were wrong:**
- **The guard's gap is the population read, not the corpus.** Rows on positions that recur across games (3.7 % of
  rows, drawn endgames) gain ten times the average, and the fixed set keeps all of them where the prepared samples
  keep half. On one population the three sets agree (0.44 to 1.88 errors); HEAD's games and the corpus's engine's
  agree. **No regeneration.** `.tuning/s126/guard/ruling.txt` carries the ruling for the SPRT script.
- **Nothing moved at flat gain.** Every far mover earns on fresh games (the queen's cells 25 to 27 at 8 errors).
- **About half the gain is a change of scale by phase**: the endgame scores fall by about a fifth and the
  middlegame's rise by about a seventh, because K per phase at HEAD reads 0.81 in the endgame and 1.42 in the
  middlegame on the law-correct labels. The search's margins were set on the old scale. That is the named risk of
  the SPRT.
- **DEC-379:** the candidate (`.tuning/s126/fit/r2_m325/e20000/fit.hpp`, sha256 `418c9103...`, margin 325) is pasted
  and played as fitted, DEC-371's one `{0, 5}` SPRT. On H0, after the 32+0.32 estimate, the next candidate holds K
  per phase (a tuner option behind three tests, written unbuilt while the SPRT plays). On H1 it ships and S127
  refits the search on the new scale. The methods study's first proposal (a pull toward the shipped vector) is not
  adopted: its premise is contradicted by the readings.
- **Next:** a fresh agent pastes the constants and the margin in a worktree, re-derives the goldens by their
  scripts, runs both suites and DEC-371 (9)'s guards, and fills `adocs/data/S126_sprt.sh`; the coordinator
  launches the SPRT with `.tuning/coord/NO_COMPILE` up. S362 (the gate's own test) is being written in
  `../chesso-s362` and stops compiling while the match plays.

## 2026-12-01 20:25: the methods study is in; S126's two stops are being read by measurement

**S367 is in** (`adocs/methods_study.md`): the second half of the owner's request, what could be better within the
rules. Its seven proposals, ranked, each with its price and who decides (section 15), **none adopted and no step
created; they are put to the owner**: (1) the refit holds the directions its data does not determine, a pull
toward the shipped vector with its strength chosen on fresh games (the coordinator's, and already before S126's
phase 3); (2) a run record and a queue of pre-registered runs so a night is used to its end; (3) a study of the
stopping rule on the ledger's own paths, any new rule the owner's; (4) S152's claim read with more anchors near
the mark at the procedure's 668 games a pairing and a random-effects interval beside R; (5) fresh games decide
and report a fit, the fixed set only stops it; (6) a near pin beside the drift series' pin; (7) S127's lane at a
longer control, recommended as no change. Its findings on the way: `datagen`, `margin_census` and `feature_audit`
parse numbers without an end check (S365's to read), a stale `DEV_MANUAL.md` sentence on S220, and DEC-368's
trigger would not have fired on the case it cites.

**S126's phase 3** runs in `../chesso-s126c`: the two stops below are read by measurement before any ruling.

## 2026-12-01 19:40: the fit ended and stopped twice for the coordinator; the audit is triaged

**S126's fit ended 19:24, `S126-FIT-DONE`:** two margin rounds (275, then 325), a patience stop at best epoch 4000,
validation 0.084846 to 0.081738 at the training K, 0 groups zeroed, the clamp binding on 0.163 % of rows at 325.
Pieces: pawn 84 to 96, knight 371 to 366, bishop 352 to 335, rook 519 to 515, queen 983 to 1025. Candidate
`.tuning/s126/fit/r2_m325/e20000/fit.hpp` (sha256 `418c9103...`). **Nothing is pasted. Two stops are open:**
- **The guard stopped on its second condition** (`S126-GUARD-STOPPED`, `.tuning/s126/guard/reading.txt`): the gain on
  HEAD's guard games is +0.002197 +/- 0.000127 (17.3 errors, condition 1 passes), on the fixed set at its own K
  +0.002852 +/- 0.000133; they differ by 0.000655 against 0.000474 allowed. Beside it S122's side sample, fresh
  games of the corpus's own engine, reads +0.002274 +/- 0.000123: the same as HEAD's games and not as the fixed
  set. DEC-371 (1)'s recommended answer is regeneration by HEAD; the side sample says the gap is between the
  fixed set and any fresh games, not between the two engines.
- **The movement report shows cells walked far at flat gain** (DEC-371 (5)): 50 columns moved by 200 or more and
  12 by 400 or more. `mobility_queen_mg[25..27]` 79 to 1502 and `_eg` -22 to -980; a king square of the
  middlegame table 661 to -55; `ks_curve_mg[constant]` -96 to -670 with `[queen attackers]` 175 to 658;
  `ks_curve_eg[queen attackers]` -512 to -703.
- **Next:** a fresh agent reads both stops by measurement (what the thin cells cost on each held-out set, why the
  fixed set reads higher than fresh games) and proposes the remedy; trial fits are an hour each and the
  coordinator launches them. No paste and no SPRT until both stops are ruled.

**The audit of the tools and methods is triaged** (`adocs/audit/2026-12-01_tools_methods.md`, twelve findings, four
medium, eight low, no recorded verdict shown wrong): S361 (`fastchess.sh` knows what build it plays, F01 and F02),
S362 (the gate is held by its own test, F03, F07, F08, F10, F11; ahead of S350 and S359), S363 (the harness
resumes a stopped match itself, F04), S364 (the SPSA driver, F05 and F06; before S127), S365 (the tuner's
numbers, F09), S366 (the release script, F12). Its four regression tests are in `tests/`, red and unregistered
until their steps land. **S367** is the other half of the owner's request: a ranked, costed list of improvements
to the methods, each checked against the rules, for the owner to choose from.

## 2026-12-01 18:30: the owner's correction: no network before the 3000 mark; the fit is running

**The owner, about 18:22:** "Ciirection. we are not bulding network yet, only after the 3000 Elo". **DEC-378**: S029
stays parked until S152 reads the mark, for agent work as for the machine; DEC-377's items (1), (2) and (6) are
void; S360 is parked with S029; the question on the trainer's dependency is withdrawn and the three choices of
DEC-372 (2) are next raised at S152's reading. Nothing had been started. **In the section below, every sentence
that says the network's agent lane is open is void**; the rest stands. The coordinator's rule for itself, from
the correction: a general authorization covers work inside the recorded plan and answers no question put beside
it.

**Live: S126's fit**, launched 18:22 from the main tree at `e6037c2` (`adocs/data/S126_refit.sh fit`, wrapper PID
2784132, console `.tuning/s126/fit_console.txt`, markers `^S126-FIT-(DONE|FAILED|STOPPED)`): round 1 at margin
275, K 1.2240 held, 1131 free columns, the readings re-taken on clean builds first (`S126-PRECHECK-DONE`). A
patience stop is expected in 22 to 27 min, the cap at 1 h 40 m. **No gate passes while it holds the cores.** Then
`guard`, the movement reading, the paste and the goldens by a fresh agent, and the one SPRT overnight.

## 2026-12-01 18:25: S126's tooling is in and the fit is next; the owner opened the network's agent lane; an audit runs

**The owner, about 18:00:** "Perfect, i authorize to proceed whith the tasks that you think would be beneficial to
reach the prefixed goal. Also run an adversarial review on the tools and methods ... consult me if you are in
doubt". **DEC-377** records it as read: phase one continues with the network in it; **the network's agent lane is
open, no agent runs a training**; Stash v21.0 leaves the anchor set at its next extension; runs are queued for the
night. **Still asked:** the trainer's dependency (PyTorch and CUDA recommended; DEPS wants a named yes), and the
generation's node budget when the lane reaches it. S360 writes the lane's step files.

**S126, phase 2 landed** (the stages of `adocs/data/S126_refit.sh`, `adocs/data/S126_sprt.sh`, the tie-order test,
the refusal's gap closed, the terms `king_safety.attackers`, `.shield`, `.files`):
- **The fit stopped on its own pre-registered reading and was ruled, DEC-376:** `king_safety_eg[queen attackers]`
  read R-squared 0.9913 on the curve's columns, past 0.99. The linear king-safety five stay at their shipped
  values (ten columns; DEC-170's structural answer, DEC-353's precedent); the refit frees **1131 columns, rank
  1084, nullity 47**. Six ties inherited (S121's four, S125's two). K fitted once, 1.2240 on the filtered corpus
  (6290136 rows of 137618 games, DEC-373). The guard's agreement test reads each set at its own K.
- **Next, by the coordinator, from the main tree:** move `.tuning/s126/pre/` aside; `audit`, `k`, `ties`, `ksr2`
  and `precheck` on the landed tree's clean builds (commands in `S126_refit.sh`'s header); then `fit` detached
  (markers `^S126-FIT-(DONE|FAILED|STOPPED)`; a patience stop is expected in 22 to 27 min, the cap 1 h 40 m),
  then `guard`. Read `movement.txt`, the curve's columns first, before any paste. Then a fresh agent pastes the
  constants and re-derives the goldens in a worktree (the owner's stops read first), and `S126_sprt.sh` plays
  the one `{0, 5}` SPRT overnight with `.tuning/coord/NO_COMPILE` up.
- A lead recorded and not acted on: the curve's endgame half is switched off under a queen attack by a weight
  at -512 that 1694 rows see.

**An adversarial audit of the tools and methods runs** (`adocs/audit/2026-12-01_tools_methods.md`, untracked until
its triage): on its return every finding becomes a step or a recorded decision and the plan is shown to the owner.

## 2026-12-01 15:25: S126 is open with phase 1 landed; S343 and S347 are in; the guard games are playing

**Committed since the section below, none pushed:** `7940af7` (S126 opened with its research pass), `f7c703f`
(S126's phase 1: `--hold-levels`, `feature_audit`'s free-set line, `verify_fit.py` at 1214; measured on S122's
corpus: free set 1141 columns, rank 1094, nullity 47, all dead or held, K 1.2171), and S343's proposal.
- **S126's phase 1 fast check:** the projection is right; two lows, both given to phase 2 with a failing test
  first: the order of `copy_ties` and `hold_levels` in `fit_step()` is untested and the refit's queen ties depend
  on it; `mobility_levels_held()` passes a free set with material and mobility free and the tables frozen, which
  DEC-371's free set is not.
- **Live: S126's guard games**, 12000 games of HEAD's `datagen` at the corpus's settings, `--leaf qs`, seed
  2027126000 (checked against 28 logged runs), launched 15:22:16 by `adocs/data/S126_refit.sh sample` from
  `../chesso-s126b` (engine `f7c703f`, bench 4707943, the binary frozen in the output): console
  `.tuning/s126/sample_console.txt`, output `.tuning/s126/sample/`, markers `S126-SAMPLE-(DONE|FAILED)`, due
  about 17:00. **No gate passes while it holds the cores** (the tune build's plant tests time out), so nothing
  is committed until it ends.
- **S126's phase 2 is being written in `../chesso-s126b`** (at `f7c703f`): the guard games' stage first, then the
  tie test, DEC-373's filter, the audit and K on the filtered corpus, the tie list, the king-safety R-squared, the
  `fit`, `guard` and SPRT scripts. **The coordinator launches every run**: the 12000 guard games (about 1 h 40 m),
  then the fit, then, after the paste and the goldens by a fresh agent, the one `{0, 5}` SPRT overnight.
- **S343's fast check** found the proposal had an agent training Net 0, against DEC-015 as amended by DEC-041;
  fixed before landing, with its options completed to DEC-265's form and C6 split: C6 is the data policy alone
  (unchanged), **C6n is the generation's node budget, open, and asked of the owner only when S029 un-parks**.
  DEC-372's Context counts "nine choices"; with C6n they are ten, and its rulings stand as written.
- **S346 is in**: `plan.md`'s "Where chesso stands, 2026-12-01" is rewritten from S267's reading and the 35
  ledger verdicts since `1680439`, and "What this costs" prices only the open entries: the machine's order S126,
  S152, S127 at 34.3 / 57.3 / 148.2 h with S126 at DEC-371's price, 3 verdicts, up to 9 with the conditional
  ones. **DEC-375 retires the forecast table "What the gap needs"**: it forecast a landing near 2900 from two
  transfer ratios, and the reading missed it by more than a factor of two in self-play Elo; the arithmetic is in
  `adocs/data/S346_retired_forecast_arithmetic.md`. S359 is filed: a gate rule against a stale standing.
- **The guard games ended 17:07**, `S126-SAMPLE-DONE`: 12000 games, 1509601 rows, 1 h 45 m, in
  `.tuning/s126/sample/` (pool sha256 `e48834a9...`). The live-run bullet below is history.
- **S344 is in**: fifteen open step files carry a dated section saying what the decisions since made of them;
  S025 and S265 now have Open entries marked reserve. **DEC-374** rules what it found unruled: if S126 reads H0,
  S152 runs next on the engine at HEAD; a tail screen back from the reserve trains on the rows the shipped
  constants were last fitted on; S133's SPRT is owed only on a passed screen; S126's price is DEC-371's. S126's
  own amendment is in `.tuning/coord/S344/S126_amendment.md` and is pasted when phase 2 lands.
- **S347 is in**: the hours the machine ran, and capacity priced in four options for the owner, none taken. Its
  fast check corrected the recommendation's price: renting through phase two is $66 to $86 a `{0, 2}` verdict on
  demand, not $2 to $6, so only a qualifying test of a few dollars is recommended before phase two, and queued
  nights stay the first recommendation. `plan.md`'s cost paragraph now states days at the record's rate.
- Worktrees removed at their steps' close, blobs verified: `../chesso-s267`, `../chesso-s267r`, `../chesso-s352`.

## 2026-12-01 14:50: S352 is in; S126 opens next with its research pass, then the guard games

**Committed since the section below, none pushed:** S267's record (`5db74d7`) and S352, `datagen` reading mate
before the fifty-move clock (fast check: one low, a recorded command that did not reproduce, fixed first). DEC-373
records that S352's count is a bound, at most 9 of S122's 150000 games, and that S126's training corpus drops
those 9 with the 397 games stopped at the ply cap, by a filter on game id; the fixed validation set is not
touched. In the section below, the S352 bullet under "In hand" is done; the rest stands.

## 2026-12-01 14:40: S267 is read and closed; S126's refit is next; three questions wait on the owner

**The reading (S267, in `plan_done`; `adocs/data/S267_*`):**
- **The gate passed.** Drift point, HEAD `81db9a3` against `1680439`, 8+0.08, Hash 16, 2000 games: Elo +334.88
  +/- 18.89 where 232 is needed. 0 forfeits, DEC-363's bins STANDS.
- **R = 3043.08, h 29.78, over six anchors, spread 71.1**, at 10+0.2, Hash 128: DEC-366 (3)'s outcome (a). **A
  reading and not the claim, which stays S152's.** The gauntlet was played twice and `rating.sh` voided both on
  Stash v21.0's time forfeits (9, then 10 of 668; every other engine 0). The first is read nowhere. The second is
  read over the six other anchors by DEC-370, written before its first game and blind to any R. No seven-anchor
  mean exists. Beside R, moving nothing: the fitted line 3034.4 +/- 45.4 at 3000, the near-mark mean 3042.77.
- **32+0.32 on the drift's pair**, Hash 64, 2000 games: Elo +342.04 +/- 18.69, nElo 498.45 +/- 15.23, 1.055 +/-
  0.047 of the 8+0.08 nElo; an estimate, it enters no outcome. 0 forfeits, bins STANDS.
- Runs archived: `chesso_S267_reading_2026-12-01.tar.xz` (sha256 `1a09a4a0...`), the void run inside and marked.
  The run directories are still under `.tuning/`; nothing was deleted.

**Decided on the owner's delegation of 2026-12-01, shown to the owner, each reversible by the owner:**
- **DEC-370**: the six-anchor fallback above.
- **DEC-371**: S126's design. 1141 shipped columns freed and 73 frozen, S122's corpus guarded by 12000 fresh games
  of HEAD, K fitted once and held, the mobility levels held by projection (`--hold-levels`), one `{0, 5}` SPRT at
  8+0.08, no bisection, the 32+0.32 estimate on H0.
- **DEC-372**: outcome (a) applied. Order on the machine: S126, then S152's claim on the refit engine, then S127
  while the network is parked, behind the first shipped net once it is opened (earlier when the machine would
  idle). S102's screen, S266 and S133 are reserve, S102's and S266's files back in `plan_todo/`. New fillers
  S357 and S358.

**The owner's, asked on 2026-12-01 and not yet ruled; nothing is done on them and S126 does not wait:**
1. Does the network's agent lane start now, beside S126 (the coordinator's recommendation), or wait for S152's
   claim, or does phase two open? Until ruled S029 stays parked (DEC-179) and phase one continues (DEC-014).
2. The trainer: an own Python trainer on PyTorch and CUDA (recommended; a dependency, DEPS), an own C++ trainer
   on the CPU, or another. `adocs/past_the_mark_proposal.md` section 7 prices each once S343 lands.
3. Stash v21.0 as an anchor: drop it and add a replacement near 2700 when the set is next extended
   (recommended), keep it under DEC-370's rule, or raise its limit. Until ruled DEC-370 stands for any gauntlet.
4. Machine time: the workstation left on overnight (recommended; S347 prices the idle hours), or as it is.

**In hand, not yet committed (each a diff against `81db9a3`, applied next in this order):**
- S343's proposal and S347's capacity pricing, documents; S126's research section.
- S352, written and being built in `../chesso-s352`: `datagen` reads mate before the fifty-move clock. Its accept
  (3) can only be an upper bound, since the corpora keep no final positions; a decision records that at landing.
- S126's phase 1 in `../chesso-s126`, written and unbuilt: the level hold in `tools/tuner_groups.hpp`, the flag,
  `feature_audit`'s free-set rank line (expected: rank 1094, nullity 47 = 32 dead + 7 gauges + 8 levels).
- **Then the machine:** the 12000-game guard datagen at HEAD (about 1 h 40 m), the fit, the goldens, and the one
  SPRT overnight. S346 is unpaused and rewrites `plan.md`'s standing and cost sections from this reading.

**Worktrees to remove at their steps' close, blobs verified:** `../chesso-s267` and `../chesso-s267r` (S267 is
closed with this commit), `../chesso-s343`, `../chesso-s347`, `../chesso-s352`, `../chesso-s126`; and
`../chesso-s102p1`, `../chesso-s102p1b`, now that S102's record is settled as reserve.

**Machine notes:** disk at 98 %, 11 GB free (S358). The tune build's three `test_tuner_gradient_plants_*` tests
time out at 60 s when another process holds the cores (seen twice today, 7 to 20 s alone): the suite is run with
nothing else on the machine. Do not pipe a closed stdin into Blunder's binary; it spins.

## 2026-12-01 02:30: S349 and S102's phase 1 are in; S267's prep lands next, then the gauntlet

**Committed since the section below, none pushed:** `5a3bfe4` S349 (`rating.sh` identifies its candidate; fast check
one medium and three lows, fixed first; ledger 67 runs) and `c41996f`, S102's phase 1 with DEC-361's per-column step (47 files,
`No functional change`, bench 4707943; fast check nothing blocking). S102 stays in `plan_current`: its screen waits
on DEC-366's outcome and on S126. Its fast check's lows, recorded and not acted on: `ADAGRAD_HOLD_STEP` 3 -> 2 and
`CLAMP_PUSH` +40 -> +50 are rule-picked by their scripts with thin margins (the hold case's smallest plain walk
0.1133, 11 times its floor; the clamp case 1.72e-7 against 2e-7); the factor case reads 8.31e-7, 1.20 under its
bound; `tests/test_tuner_box.sh` hard-codes `tail -n 37` for the appended blocks.
- **The weekly `gate_extra`, read by stages on 2026-12-01:** on S102's worktree (`src/`, `tests/` and `tools/`
  byte-equal to HEAD's) prose, citations, debug, sanitize ok and clang `GATE-EXTRA-DONE` on its second run, the
  first having timed out one test at 60.07 s under another agent's load (25 s alone); on HEAD `c41996f` the perft
  stage `GATE-EXTRA-DONE` (`.tuning/coord/gate_extra_perft_2026-12-01.log`). No single run held all six.
- **Worktrees removed at their steps' close, blobs verified:** S124's two (the screen's fits and logs, part B's
  frozen build and P1's run directory copied to `.tuning/coord/S124/keep/` first), S341's (evidence to
  `.tuning/coord/S341/`), S349's. Left: `../chesso-s102p1b` and the superseded `../chesso-s102p1` until S102's
  record is settled, `../chesso-s267` until its prep lands.
- **DEC-369, committed with the prep,** makes the reading exact: h is the t half-width of the seven-anchor mean; the day's list; the gate first; the
  32+0.32 pair is HEAD against `1680439`; a stopped gauntlet or drift point restarts from zero, the 32+0.32 run
  resumes under DEC-362; R enters `specs.md` as a dated reading that is not the claim; no commit from the gauntlet's
  launch to the last run's end.
- **S267's prep is committed and S267 is in `plan_current`.** The pins (`head`, `bench`, `cand_sha256`) live in the
  untracked `.tuning/coord/S267/pins.env`, because a tracked edit would trip S349's `-dirty` test; the reader
  follows the candidate's name `chesso-<sha>`. **The launch sequence is in S267's step file, section "2026-12-01":**
  no tracked change; `cmake --build build -j12`; the binary answers HEAD's sha and benches 4707943; write
  `pins.env`; `adocs/data/S267_reading.sh check gauntlet` ends `S267-CHECK-OK`; create `.tuning/coord/NO_COMPILE`;
  launch the gauntlet detached, read its banner with the script's `banner` stage, arm the watcher (ceiling 28800 s,
  markers `RATING-RUN-(DONE|FAILED)`); then the drift point, then the 32+0.32 run, each the same way. **No commit
  on `achesso` until the last of the three ends** (DEC-369 (7)). A stopped gauntlet or drift point restarts from
  zero; the 32+0.32 run resumes under DEC-362.

## 2026-12-01 02:00: S124 is done; the audit bundle is committed; S349 and S267's prep land next, then the reading

**Committed, none pushed:** `3c91ba6` (the two reviews, DEC-364 to DEC-368, S343 to S354, the new order) and the
record that moves S124 to `plan_done`: part B H0, Elo -2.69 +/- 4.48, LLR -2.98, 11358 games, 5 h 24 m over two
segments. DEC-362 (3) and (4) hold (segment 1 -1.80, se 2.42; segment 2 -9.61, se 7.00, 651 pairs; z +1.05);
DEC-363's bins clean. **The coordinator's ruling: the run stands.** The candidate's rate against the reference's
moved from -0.50 % to -0.93 % across the stop, both sides inside DEC-362 (4)'s 3 %; two read-only review agents
ran beside segment 2 and the cause is not established. The machine was also booted once between the segments,
2026-11-25 11:19 to 11:57, same kernel, state and binaries at their sha256. Archive
`chesso_S124_partB_sprt_2026-12-01.tar.xz` (sha256 `a1d07c61...`).
- **A reading S126 inherits (`adocs/data/S124_adjudication.txt`):** every run's result is made by its
  resignations, and with F1 live the resignations the candidate loses wait for its own scaled report, 13.6 plies
  on average in F1's cells against 2.4 in part A. It does not show any result changed. A term that scales the
  reported score meets the harness's adjudication; S126's research pass says what it does about that.
- S124's worktrees `../chesso-s124p2` and `../chesso-s124spsa` go now, after the fits, logs and P1's run files
  only they hold are copied to `.tuning/coord/S124/keep/` (the step file's close lists them).
- The ledger's row for part B is regenerated with the next commit.

## 2026-12-01 01:20 (superseded above where they differ): part B read H0 and S124 closes; the plan is reordered on two adversarial reviews

**Nothing plays. Four agents work in the compile window; the next thing on the machine is S267's reading.**

**Part B (F1's cells alone) read H0** 2026-12-01 01:06, pooled over two segments (DEC-362; resumed 00:29 after the
boot, the regime at its recorded sha256): Elo -2.69 +/- 4.48, nElo -3.84 +/- 6.39, LLR -2.98, 11358 games, 0
forfeits. Not yet checked or recorded: one agent runs DEC-362 (3) and (4), DEC-363's bins and the record, and
writes S124's closing sections. **By DEC-364 part C is not played and S124 completes with the family at its
identity; by DEC-365 mop-up stays at zero.**

**The owner asked on 2026-12-01 for two adversarial reviews on Fable 5.2, a plan from them, shown and started.**
Both ran on clean contexts, briefed with the audit skill's four facts and the machine rule only.
- `adocs/audit/2026-12-01_plan_adversarial.md`: 12 findings, 4 high. The engine may have stood at the mark since
  2026-11-01, unread (F01); no rule for a reading at or above it (F02); nothing exists past the mark (F03); six
  landed fits rest on labels DEC-349 found wrong, their refit sixth in line (F04). Homes: DEC-364 to DEC-368, S267
  and S126 moved, new steps S343 to S347.
- `adocs/audit/2026-12-01_adversarial.md`: 8 findings, 2 medium, 6 low, none in the engine's play. Homes: S348 to
  S354. F02, `rating.sh` never identifies its own candidate, is S349 and lands before the gauntlet. Its four
  regression tests are untracked under `tests/`, unregistered, red by design; each lands with its step. Its note
  that `2026-09-10_adversarial-F16`'s status line reads "planned" did not reproduce: the line reads closed, S122.

**The order now (plan.md's Open list):** S124 closing; S102's phase 1 landing only; S349; **S267, the reading**
(DEC-366: a seven-anchor gauntlet at 10+0.2, the drift point against `1680439`, the 32+0.32 reading, on HEAD,
about 8.5 h, outcomes written first); **S126, the refit on the law-correct corpus** (DEC-367); S127, verified at
both controls (DEC-368). S102's screen, S266 and S133 run only as DEC-366's outcome says. Beside the machine:
S343 (a costed proposal for what follows the mark), S344, S347, S345, S346 and the audit's fillers.

**Working now, each in its own tree, none committing:**
- S124's record and close: main tree, documents only, unstaged.
- S102's phase 1 rebase, resumed: `../chesso-s102p1b`; left were the clang reading, the gates, the landing diff.
- S349: `../chesso-s349`; landing diff to `.tuning/coord/S349/`.
- S267's pre-registration, scripts and reading tools: `../chesso-s267`; prep diff to `.tuning/coord/S267/`.

**The coordinator's sequence from here:** gate and commit, in this order, (1) the two audit reports with DEC-364
to DEC-368, the twelve new step files, the two amended ones and `plan.md` (this file with it); (2) part B's record
and S124's move to `plan_done`, then `tools/ledger.py`; (3) S349's landing after a fast check; (4) S102's phase 1
after a fast check, `No functional change`; (5) S267's prep. Then the coordinator fills S267's pin, creates
`.tuning/coord/NO_COMPILE`, and launches the gauntlet, then the drift point, then the 32+0.32 reading. While they
play: S343, S344 and S347 start, documents only. A full weekly `tools/gate_extra.sh` is owed in this window too
(last `GATE-EXTRA-DONE` over every stage 2026-11-05). S124's two worktrees go at its close, blobs verified.

**For the owner, asked 2026-12-01, nothing blocks on it:** measurement capacity. The record shows about 3 hours of
verdict play a day since October and 18 days with none; the plan's schedules assume 18. Options: the workstation
left on overnight or around the clock (the coordinator's recommendation), rented cores, or as it is. S347 prices
them. DEC-364 to DEC-368 were taken on the owner's delegation and shown; any of them is the owner's to reverse.

## 2026-11-13 12:15: HANDOVER for a fresh session (the owner shuts the workstation down)

**Read this section first; it is enough to act on.** Part B of S124's bisection was stopped on the owner's command
and is **resumed after the boot, not restarted** (DEC-362). Nothing of this session runs; no watcher is armed;
`.tuning/coord/NO_COMPILE` is removed.

**Part B at the stop.** F1's cells 0, 1, 9 at 46, 0, 20 alone, `{0, 5}` nElo at 8+0.08, Hash 16, `noob_3moves.epd`,
concurrency 12, cap 20950 rounds. Segment 1: 2026-11-13 07:20:57 to 12:08:21, SIGINT to fastchess, total time
04:47:26, the wrapper's `SPRT-RUN-FAILED: exited 1` expected. Last report: 10040 games, Elo -1.76 +/- 4.75, nElo
-2.53 +/- 6.80, LLR -2.09 of -2.94, Ptnml [325, 1199, 1997, 1200, 299]. Saved state `config.json` sha256
`e59ab802ec29f0a1...`: 10056 games, W 2661 L 2713 D 4682, pairs 5028 (WW 299, WD 1202, WL 861, DD 1139, LD 1202,
LL 325), the sums exact (DEC-362 (3)). 0 forfeits (`tools/forfeit_report.py`, rc 0). `games.pgn` holds 10060 games
(sha256 `ff8bbfbe32a0d872...` at the stop). Console `.tuning/s124b_sprt.console`, out
`.tuning/sprt_s124_20261113_072057/` (`candidate.diff` blob `9c54781f5309`). Copies with `SHA256SUMS` in
`.tuning/coord/S124/partB_resume/`: the state, the console, `fastchess.log`, the candidate binary.
- The run's worktree is `/home/max/ws/chesso-s124p2` (branch `s124p2`, HEAD `7214ce5` = REF, part B staged, 10
  files, sha256 `26484f5e...`, the pin an unstaged edit of `adocs/data/S124_sprt.sh`, fastchess's `config.json` in
  its root): **do not commit, reset, build or clean there.**
- Binaries: candidate `/tmp/chesso-candidate.eP57w4`, sha256 `05bdb5e098cbe700...`, equal to the worktree's
  `build/src/chesso`; `/tmp` does not survive a boot, the kept copy is
  `.tuning/coord/S124/partB_resume/chesso-candidate.eP57w4`. Reference
  `../chesso-s124p2/.ref-builds/7214ce5/build/src/chesso`, sha256 `26f526638ee4e05b...`. Regime: kernel
  `7.2.15-76070215-generic`, `fastchess alpha 1.8.1 20260720-daa3ea2`, book sha256 `2011193b4854...`, governor
  `powersave` (read, not set).

**AFTER THE BOOT, in this order** (done once already for part A on 2026-11-13, it worked):
1. Check `uname -r`, `fastchess --version`, the book's and both binaries' sha256, and
   `cd .tuning/coord/S124/partB_resume && sha256sum -c SHA256SUMS`, and that `../chesso-s124p2/config.json` equals
   the saved copy. Anything moved: the run is void (DEC-362 (2)), part B restarts from zero with
   `adocs/data/S124_sprt.sh` as pinned and a new console name; a kernel move also owes the A/A first (DEC-143).
2. Nothing else on the machine (`cat /proc/loadavg`, `ps aux --sort=-%cpu | head`); never touch another session's
   processes.
3. `cp -p .tuning/coord/S124/partB_resume/chesso-candidate.eP57w4 /tmp/chesso-candidate.eP57w4`, check its sha256.
4. Resume, detached, from the worktree, one line, the PID from `$!`:
   `cd /home/max/ws/chesso-s124p2 && nohup setsid -w bash -c 'fastchess -config file=config.json; rc=$?; python3
   tools/forfeit_report.py --max-pct 1.0 /home/max/ws/chesso/.tuning/sprt_s124_20261113_072057/games.pgn; echo
   "SPRT-RUN-$([ $rc -eq 0 ] && echo DONE || echo FAILED) rc=$rc"' >
   /home/max/ws/chesso/.tuning/s124b_sprt_resume1.console 2>&1 & echo $!`
   (put the `cd ... && nohup ...` on its own command line; chained after other `&&` commands the `$!` is a subshell).
5. Read the first report: games above 10056, the same two names and bounds. Arm the four-exit poll watcher on the
   second console (AGENTS.md WATCHERS; markers `SPRT-RUN-(DONE|FAILED|INVALID)`, ceiling 40 h awake). Create
   `.tuning/coord/NO_COMPILE` while it plays.
6. Nothing compiles and nothing is committed while it plays. Another owner's stop repeats this with `resume2`.
7. At the verdict, one Opus agent: DEC-362 (4) by `adocs/data/S124_partA_segments.py` adapted to part B (segments'
   Elo, void past 2.58 standard errors of the difference; each side's nodes per second, void past 3 %; **fastchess's
   own accounting is the count, no pair is dropped as a duplicate**), the ten-minute bins (DEC-363), the abort rule,
   then the record: one trimmed log of both consoles as `adocs/data/S124_partB_sprt.log`, the played diff, DEC-220's
   block, the archive; the coordinator gates, commits, runs `tools/ledger.py`. H1: F1's three cells land after the
   tree is rebased onto `achesso` and `test_audit_design`'s first case is settled, `Bench: 4707943`. H0 or no
   verdict: zero at this control. Either way the same agent builds part C's tree, F2's ten cells from the screen's
   decided F2 fit, against what has landed, and the coordinator pins and launches it.

**In the compile window at part B's verdict (while part C's tree is built):** finish S102's phase 1 rebase, state
in the section below and in `.tuning/coord/S102/S102_rebase_state.md` (worktree `../chesso-s102p1b`, everything
staged, staged diff `S102_rebase_stage4_wip.diff`, sha256 `f53775f3...`): the clang build and clang reading of
`S124_factor_gradient_rows`, `assemble.sh`, the completion command, `gate_extra`, `tools/gate.sh --message`, the
landing diff; then a fast check and the commit, `No functional change`; widen `touches:` as the agent proposed. Its
base is `e6ef283` plus S341's diff, which is `2e25582`'s content for those files; apply the landing diff on
`achesso` with `git apply --3way --index` (never `git stash`). Also owed: a full weekly `tools/gate_extra.sh` (last
`GATE-EXTRA-DONE` over every stage 2026-11-05; the clang stage alone read `GATE-EXTRA-DONE` on S341's tree
2026-11-13), and a step for `adocs/data/S124_phase1_plants.patch`, which no longer applies past `5048611`.

**Waiting on the owner, nothing blocks on it:** does mop-up ship anyway for its conversions (the question in full
is in the section of 07:00 below; the coordinator continues with mop-up at zero); and whether part A should be
replayed for the speed dip DEC-363 kept (the coordinator kept it).

**How the coordinator works here (the owner's standing instruction):** it implements nothing itself; one fresh Opus
5.5 agent at xhigh effort per step; it holds the machine, owns `plan.md`, `status.md`, `specs.md`, `decisions.md`
and commits; never pushes; few questions to the owner, each restated whole with what every answer implies;
strength and correctness before machine time; the governor is read and not set.

## 2026-11-13 07:30: part B was started; S341 and S340 done; S102's rebase paused at the sentinel

**Started: bisection part B's `{0, 5}` nElo SPRT** (F1's cells 0, 1, 9 at 46, 0, 20 alone), started 07:20:57, wrapper
PID 1353189, fastchess PID 1353399, console `.tuning/s124b_sprt.console`, out `.tuning/sprt_s124_20261113_072057/`
(`candidate.diff` blob `9c54781f5309`), from `../chesso-s124p2` against `7214ce5`; cap 41900 games, 19.86 h at
the worst; watcher armed, ceiling 40 h. The banner read as pinned. The pin's sentence is dated 07:25 and was
written before the first game; the run started at 07:20:57. DEC-141's second tier before it: 8 Debug games, 0
`Assertion`, 0 disconnects, bench 4707943. **Nothing compiles and nothing is committed while it plays; this edit is
uncommitted. `.tuning/coord/NO_COMPILE` exists and is removed when the match ends.**
- **If the owner stops it (DEC-362):** `kill -INT` fastchess's PID, copy `../chesso-s124p2/config.json`, the console
  and `fastchess.log` into `.tuning/coord/S124/partB_resume/` with a `SHA256SUMS`, commit the handover. The
  candidate binary fastchess plays is `/tmp/chesso-candidate.eP57w4`; a copy is already in that directory, the reference is
  `../chesso-s124p2/.ref-builds/7214ce5/build/src/chesso`. After the boot: the handover section of 2026-11-12 below,
  steps 1 to 8, with `partB` for `partA` and a console `s124b_sprt_resume1.console`; the rehearsal is done and
  need not be repeated; **do not drop any "duplicate" pair from the PGN, fastchess's own accounting is the count**
  (`adocs/data/S124_partA_segments.py` is the segments reading to reuse).
- **At the verdict:** each side's nodes per second in ten-minute bins first (DEC-363), the abort rule, then the
  record commit with DEC-220's block, the ledger, the archive. H1: F1's three cells land after one agent rebases
  part B's tree onto `achesso` (S341's population and, if landed, S102's B1 re-derive `test_tuner_gradient`'s
  goldens there) and `test_audit_design`'s first case is settled; `Bench: 4707943`. H0 or no verdict: zero at this
  control. Either way part C, F2's ten cells, follows against what has landed.

**Committed this morning, none pushed:** `390a043` part A's H0 record (DEC-363 with it), `2e25582` S341's landing
with S341 and S340 moved to `plan_done` and the ledger's row for part A (66 runs).

**S102's phase 1 rebase stopped at the sentinel, 07:18, state saved.** Worktree `../chesso-s102p1b` (branch
`s102p1b` at `e6ef283`, S341's diff applied first, everything staged, nothing committed); state note
`.tuning/coord/S102/S102_rebase_state.md`, staged diff `S102_rebase_stage4_wip.diff` (sha256 `f53775f3...`, 46
files), draft message `phase1_commit_msg.txt`. Done and verified there: delivery A and B1 applied, conflicts
resolved, DEC-361 written in, every golden re-derived by its script (the factor case 8.30801e-7 at 435 on S341's
pairs; B1's other readings unchanged, 18 of 18 planted errors red), bench 4707943 and `search_bench` identical,
`test_mutant_anchors` green. **Left, in the next compile window (resume the same agent or brief a fresh one from
the state note):** the clang build and the clang reading of `S124_factor_gradient_rows`, `assemble.sh` for
`S102_rebase_goldens.txt`, the completion command in both builds, `gate_extra`, `tools/gate.sh --message`, the
landing diff; then the coordinator's fast check and commit (`No functional change`). The agent proposes widening
`touches:` for the three other steps' programs B1 edited; the coordinator agrees. **Phase 2 has no screen script
yet** and its draft pre-registration is stale in five places the agent listed (the base tree after S124's
bisection, the abort rule against DEC-362, mutant PT03 before P9 is live).

## 2026-11-13 07:00: part A read H0; S341 landing; part B was next

**Part A (mop-up alone) read H0**, pooled over two segments under DEC-362: Elo -0.27 +/- 2.95, nElo -0.39 +/- 4.33,
LLR -2.96, 24760 games, Ptnml [696, 3000, 5004, 2987, 693], 11 h 44 m played, 0 forfeits. Segment 1 2026-11-12
06:05 to 11:59 (stopped on the owner's command), segment 2 2026-11-13 00:03 to 05:53. DEC-362 (3) and (4) hold:
segment 1 +2.66 (se 2.12), segment 2 -3.20 (se 2.15), z +1.95; nodes per second +1.16 % and +0.87 % across the
boot (the governor read `performance` before it and `powersave` after, recorded and not set). Nothing lands; mop-up
stays at zero. Log `adocs/data/S124_partA_sprt.log`, played diff `adocs/data/S124_partA_candidate.diff` (blob
`361ef1a30802`), segments `adocs/data/S124_partA_segments.txt`, archive
`chesso_S124_partA_sprt_2026-11-13.tar.xz` (sha256 `1678aa5f...`).
- **A symmetric speed dip in segment 1, 09:50 to 10:20, is recorded and the run stands (DEC-363)**: both sides down
  up to 7 %, 1061 games, their ratio unchanged, no forfeit; without those pairs the rest read -0.16 +/- 3.03, LLR
  -2.69. Reported to the owner with the alternative, a replay.
- The PGN holds round 6195 twice, counted in both segments by fastchess, and three games written and not counted;
  the handover's "drop the first copies" was wrong and fastchess's own accounting is kept (the segments file).
- **For the owner, asked 2026-11-13: does mop-up ship anyway for its conversions?** P1 measured 759 -> 862 of 984
  won lone-king starts converted (KRvK 157 -> 199, KBNvK 22 -> 63 of 184, KBBvK 102 -> 126); the SPRT cannot see
  most of that, the harness resigning at 400 cp, and prices the rest at nElo -0.39 +/- 4.33; cost +0.970 % nodes;
  held-out loss slightly worse. (a) ship: one agent repairs part A's three reds on `achesso`, bench 4586026, a loss
  down to -4.72 nElo not excluded, parts B and C then replay against the new tree. (b) keep at zero: nothing
  changes; S129's tablebases would cover those endings, twelfth in the Open list. (c) measure first: an SPRT with
  resignation off, up to 20 h plus an A/A. The coordinator recommends (b) and continues on it until the owner rules.

**Part B, F1's cells alone, is staged in `../chesso-s124p2`** (HEAD `7214ce5`, REF): `endgame_scale` cells 0, 1, 9 at
46, 0, 20 (F1's decided fit, not refit), mop-up zero; 10 files, staged diff sha256 `26484f5e...`
(`.tuning/coord/S124/S124_partB_cached.diff`). **Bench 4707943, REF's**: the cells move no bench node but are live
(an H1 landing writes `Bench: 4707943`, not `No functional change`). No owner's stop fires. One red in each build,
`test_audit_design`'s first case at its precondition (the family's "Reds left" 4). On its tree, for an H1 landing
only: `EXACT_FLOOR` 157 -> 165 (166 shipping, 157 weakened; DEC-313 (1)), `CLAMP_PUSH` +40 -> +50, the probcut
row re-mined, S170's budgets C and D raised under DEC-299. Part A's tree and final state are saved first
(`.tuning/coord/S124/`, `partA_resume/config_final.json`). Launch after the pin:
`cd /home/max/ws/chesso-s124p2 && nohup setsid -w adocs/data/S124_sprt.sh >
/home/max/ws/chesso/.tuning/s124b_sprt.console 2>&1 & echo $!`.

**S341 lands in this window** (option A, DEC-359): the tree's own shuffle, the rule's two pairs, 8.30801e-7 at 435
over 5721 rows under g++ and clang++ with libc++, all four builds 61 of 61, `STAGES=clang` `GATE-EXTRA-DONE`; its
fast check found nothing blocking and three wording lows, fixed. Landing diff
`../chesso-s341/.tuning/s341/s341_landing.diff` (sha256 `220865a0...`). It completes S340.

**S102's phase 1 with B1 (DEC-361) is being rebased** by one agent in `../chesso-s102p1b` (branch `s102p1b`, off
`e6ef283` plus S341's diff); it stops compiling at `.tuning/coord/NO_COMPILE`, which the coordinator creates before
a match and removes after it, and saves its state under `.tuning/coord/S102/`.

## 2026-11-13 00:05: part A is resumed and playing (DEC-362)

**Running: part A's second segment**, resumed 00:03 from the saved state by `fastchess -config file=config.json` in
`../chesso-s124p2`; wrapper PID 67317, fastchess PID 67321; console `.tuning/s124a_sprt_resume1.console`; the PGN
and log append in `.tuning/sprt_s124_20261112_060554/`. Watcher armed, ceiling 40 h. At most 29512 games are left
to the cap, about 14 h. **Nothing compiles and nothing is committed while it plays; this edit is uncommitted.**
- DEC-362 (2), checked after the boot: kernel `7.2.15-76070215-generic`, fastchess alpha 1.8.1 20260720-daa3ea2, the
  book, both binaries and the saved state all read their recorded sha256. The candidate was restored to
  `/tmp/chesso-candidate.DIcYIH` from the kept copy.
- **The governor reads `powersave` after the boot; segment 1 read `performance`.** Recorded and not set (DEC-195,
  the owner's instruction). Read before the resume on a scratch match at 8+0.08, concurrency 12: 1903 to 1915 knps
  the candidate, 1895 to 1922 the reference, against segment 1's 1883 to 1925 and 1892 to 1935
  (`.tuning/coord/S124/nps_quarters.py`): no move a search would see. DEC-362 (4) reads it again at the verdict.
- The rehearsal (scratch, 5 min, SIGINT, `-config`, 2 min): the resume continued the saved count, 168 to 172 at its
  first report, same names and bounds.
- DEC-362 (3): the first report after the resume read 12396 games, the state 12388. **Games 12389 and 12390 were
  started again**, so the PGN holds that pair twice: drop the first copies (the last two games written before
  `GameStartTime` 2026-11-13) before any reading from the PGN; segment 1 is the first 12388.
- At the verdict: step 8 of the handover below.

## 2026-11-12 10:15: HANDOVER for a fresh session (the owner shuts the workstation down today)

**Read this section first; it is enough to act on.** The owner turns the workstation off today. Part A of S124's
bisection was playing and is **resumed after the boot, not restarted** (DEC-362, written before the stop). It
was stopped at 11:59 on the owner's command; the lines under AT THE STOP are filled.

**What was running until the stop.** Part A, mop-up alone, `{0, 5}` nElo at 8+0.08, Hash 16, `noob_3moves.epd`,
concurrency 12, cap 20950 rounds (41900 games). Started 06:05. Wrapper PID 4028674, fastchess PID 4028897. It runs
from `/home/max/ws/chesso-s124p2` (branch `s124p2`, HEAD `7214ce5` = REF, the candidate staged, the pin an unstaged
edit of `adocs/data/S124_sprt.sh`): **do not commit, reset, build or clean in that worktree.** Console
`.tuning/s124a_sprt.console`; out `.tuning/sprt_s124_20261112_060554/` (`games.pgn`, `fastchess.log`,
`candidate.diff` blob `361ef1a30802`). fastchess saves its state every 20 games to
`/home/max/ws/chesso-s124p2/config.json`. At 10:08: 8520 games, Elo +3.10 +/- 5.00, LLR 0.73, 0 forfeits.

**The two binaries (DEC-362 (2)).** Candidate: fastchess plays `/tmp/chesso-candidate.DIcYIH`, sha256
`a5b6bc74cb1855b84731f76b87b7ad2a6ad15cdd3a31ebc25d89de9b56a38354`, byte-equal to the worktree's
`build/src/chesso`; `/tmp` does not survive a boot, so a copy is kept at
`.tuning/coord/S124/partA_resume/chesso-candidate.DIcYIH`. Reference:
`/home/max/ws/chesso-s124p2/.ref-builds/7214ce5/build/src/chesso`, sha256 `26f526638ee4e05b...`. Regime at the
start: kernel `7.2.15-76070215-generic`, `fastchess alpha 1.8.1 20260720-daa3ea2`, book sha256 `2011193b4854...`,
governor `performance` (read, not set).

**AT THE STOP (the coordinator, on the owner's command):** `kill -INT 4028897` (fastchess itself; it writes its
state and exits, the wrapper then prints `SPRT-RUN-FAILED`, which is expected here and is not a verdict). Then copy
`config.json`, the console and `fastchess.log` into `.tuning/coord/S124/partA_resume/` with a `sha256sum` file,
write the saved figures below, and commit this file, `decisions.md` and `plan.md` (the gate compiles; the machine is
free then).
- **Stopped at 11:59:07 on the owner's command**, SIGINT to fastchess, which printed "Tournament was interrupted. To
  resume the tournament, run: fastchess -config file=config.json" and exited; the wrapper printed
  `SPRT-RUN-FAILED: exited 1`, expected. Total time 05:53:15. No process of the run is left.
- Saved state, `config.json` sha256 `8b8ec2c42b89fb78...`: 12388 games, W 3257 L 3162 D 5969, pairs 6194 (WW 352,
  WD 1520, WL 1033, DD 1484, LD 1481, LL 324); the sums agree (DEC-362 (3)). Copies and `SHA256SUMS` in
  `.tuning/coord/S124/partA_resume/` (the state, the console, `fastchess.log`, the candidate binary).
- Segment 1's last report: Elo +2.61 +/- 4.15, nElo +3.85 +/- 6.12, LLR 0.69, 12380 games, Ptnml [324, 1481, 2515,
  1518, 352]. 0 forfeits (`tools/forfeit_report.py`, rc 0).
- **`games.pgn` holds 12390 games, two more than the state** (sha256 `3b677b6d0fa08c4f...` at the stop): the state
  is what fastchess resumes from, so those two games may be played again. Segment 1 for DEC-362 (4) is the first
  12388 games of the file; after the resume, look for the pair written twice before reading anything from the PGN.
- The watcher on the first console ended with the wrapper; none is armed. Nothing of this session runs.

**AFTER THE BOOT, in this order (nothing below was run; fastchess's resume was last used here in DEC-111's time):**
1. Orient: this file, `plan.md`'s Open list, DEC-362. Check `uname -r`, `fastchess --version`, the book's and both
   binaries' sha256 against the lines above. Anything moved: the run is void (DEC-362 (2)), part A restarts from
   zero with `adocs/data/S124_sprt.sh` as pinned, a new console name, and a kernel move also owes the A/A first
   (DEC-143).
2. Nothing else on the machine (`cat /proc/loadavg`, `ps aux --sort=-%cpu | head`); never touch another session's
   processes.
3. Rehearse the resume once on a scratch match, outside every worktree's `config.json`: a scratch directory, the two
   binaries, `-rounds 30 -concurrency 12 -each tc=1+0.01`, `kill -INT` it after a few reports, then
   `fastchess -config file=config.json` there. It must continue the saved count with the same names and not replay
   from game 1. If it does not, stop and read `fastchess --help` under `-config`; do not touch the real state.
4. Restore the candidate: `cp -p .tuning/coord/S124/partA_resume/chesso-candidate.DIcYIH /tmp/chesso-candidate.DIcYIH`
   and check its sha256. Check the saved state's sums (DEC-362 (3)).
5. Resume, detached, from the worktree, appending to a second console:
   `cd /home/max/ws/chesso-s124p2 && nohup setsid -w bash -c 'fastchess -config file=config.json; rc=$?; python3
   tools/forfeit_report.py --max-pct 1.0 /home/max/ws/chesso/.tuning/sprt_s124_20261112_060554/games.pgn; echo
   "SPRT-RUN-$([ $rc -eq 0 ] && echo DONE || echo FAILED) rc=$rc"' >
   /home/max/ws/chesso/.tuning/s124a_sprt_resume1.console 2>&1 & echo $!`. The PGN and log append
   (`append_file` is true in the state). Take the PID from `$!`, never from `pgrep -f`.
6. Read the first report: games above the saved count, the same two names, the same bounds. Then arm the four-exit
   poll watcher on the second console (AGENTS.md WATCHERS; markers `SPRT-RUN-(DONE|FAILED|INVALID)`, ceiling 40 h
   awake).
7. Nothing compiles and nothing is committed while it plays. A second owner's stop repeats AT THE STOP with
   `resume2`.
8. At the verdict: DEC-362 (4) first -- split `games.pgn` at the stop's game count and compare the segments' Elo
   (void past 2.58 standard errors of the difference) and each side's nodes per second (void past 3 %) -- then the
   abort rule on the pooled run, then the record commit with DEC-220's block (the log is both consoles trimmed by
   `tools/trim_console.py`, one file; the gate checks the block against it), `tools/ledger.py`, the archive. H1:
   one Opus agent repairs part A's three reds on a tree rebased onto `achesso`, then mop-up lands; no owner's stop
   fires on part A. H0 or no verdict: mop-up recorded as zero at this control, and whether it ships for its
   conversions (P1, DEC-358) is the owner's. Either way part B (F1's cells 0, 1, 9) follows against what has landed.

**What waits for a compile window (between two matches), in this order:** (a) S341's landing, option A by the owner
(DEC-359): the worktree `../chesso-s341` holds the shuffle, uncommitted, and its step file; one Opus agent replaces
DEC-356's pair by the rule's two pairs, re-derives under both compilers, gates all four builds; then
`STAGES=clang tools/gate_extra.sh` must end `GATE-EXTRA-DONE`, which completes S340, and a full weekly `gate_extra`
is owed (last `GATE-EXTRA-DONE` 2026-11-05). (b) S102's phase 1 with B1 (DEC-361), rebased onto `achesso` by saved
diff and `git apply --3way` (never `git stash`), from `../chesso-s102p1`; then its phase 2 screen. (c) A step for
`adocs/data/S124_phase1_plants.patch`, which no longer applies past `5048611`. After S124's bisection and S102's
verdict: S267's gate with one 10+0.2 gauntlet (DEC-360).

**How the coordinator works here (the owner's standing instruction):** it implements nothing itself; one fresh Opus
5.5 agent at xhigh effort per step; it holds the machine, owns `plan.md`, `status.md`, `specs.md`, `decisions.md`
and commits; never pushes; few questions to the owner, each restated whole with what every answer implies; strength
and correctness before machine time; the governor is read and not set.

## 2026-11-12 06:10: S124's family read H0; part A (mop-up alone) is playing

**Running: bisection part A's `{0, 5}` nElo SPRT**, started 06:05, PID 4028674 (`setsid`), console
`.tuning/s124a_sprt.console`, out `.tuning/sprt_s124_20261112_060554/` (`candidate.diff` blob `361ef1a30802`),
`7214ce5` plus the staged tree of `../chesso-s124p2` against `7214ce5`; cap 41900 games, 19.86 h at the worst;
watcher armed, ceiling 40 h. The banner read as pinned, no load warning. DEC-141's second tier before it: the Debug
binary self-played 8 games, 0 `Assertion`, 0 disconnects, bench 4586026. **Nothing compiles and nothing is
committed while it plays; this edit is uncommitted.** On its verdict: abort rule, the record commit with DEC-220's
block (H1: one agent repairs the three reds on a tree rebased onto `achesso`, no stop to rule on), then part B's
tree, F1's cells 0, 1 and 9, against what has landed. The records `7f3acee` (H0) and `eed6817` (ledger, 65 runs)
are committed.

**S124's one `{0, 5}` nElo SPRT read H0** (03:10 to 04:46): Elo -13.23 +/- 8.24, nElo -19.03 +/- 11.84, LLR -2.95,
3310 games, Ptnml [122, 428, 632, 400, 73], 0 forfeits, 2072.7 games an hour. The abort rule held. Nothing of the
paste lands: the family stays at its identity, bench 4707943. Log `adocs/data/S124_sprt.log`, played diff
`adocs/data/S124_candidate.diff` (blob `632626a385c6`), archive `chesso_S124_sprt_2026-11-12.tar.xz` (sha256
`5420340e...`, the A/A inside). Quarters +6.7, -12.2, -14.7, -32.8 (chi-square 10.05, p 0.02), nodes per second
flat within 1.3 % a side: recorded, not attributed. Three incomplete mating PVs, one search of the candidate's,
longer than Stockfish's distance, never shorter (`adocs/data/S124_sprt_mate_pvs.txt`). The owner's two stops are
moot for the family; each part reads them on its own tree.

**The A/A's reading is corrected**: `adocs/data/S124_aa_20261112.txt` prints 0.2559 +/- 0.0162 and z -1.41, not
the 0.0142 and -1.49 the pin and this file carried. The rule still holds; the pin stays as played.

**Bisection part A, mop-up alone, is staged in `../chesso-s124p2`** (HEAD `7214ce5`, REF): P1's six, every cell at
F; 10 files, staged diff sha256 `484ac455...` (`.tuning/coord/S124/S124_partA_cached.diff`); bench **4586026**.
No owner's stop fires: `EXACT_FLOOR` 167 and 155 against 157, `MATE_IN_THREE_FLOOR` 12 and 11 against 11, no
mate-carry ceiling rises, `test_tuner_gradient` green (8.61e-7 at 984). Three reds in each build, all on the family's
"Reds left": `test_engine` first-mate, `test_evaluation` "removing a piece", `test_search`'s two planted-bound
cases. The script's dry run passes. The family's tree is saved first (`.tuning/coord/S124/`, blobs checked).
Launch: `cd /home/max/ws/chesso-s124p2 && nohup setsid -w adocs/data/S124_sprt.sh >
/home/max/ws/chesso/.tuning/s124a_sprt.console 2>&1 &`, after the coordinator's sentence is pinned. Worst case
19.86 h; the harness's resignation at 400 cp hides most of mop-up, so a long run near zero is the likely one.
**Nothing compiles and nothing is committed while it plays.** Then B = F1 (cells 0, 1, 9), C = F2 (cells 0-9), each
against what has landed.

**The owner answered on 2026-11-12, recorded uncommitted in `decisions.md` and `plan.md` until the match ends:**
DEC-359, S341 takes option A (the shuffle and the rule's two pairs); DEC-360, by delegation, S267's gate and one
10+0.2 gauntlet are read after S124 and S102, ahead of S266 and S133; DEC-361, by delegation, B1 lands with S102's
phase 1. **Disk cleaned on the owner's word, 08:45:** `.tuning/s122/void_twofold`, `.tuning/coord/cleanup` and
S122's two variant trees removed (their diffs kept in `.tuning/coord/S122/`); 13 GB free. **In the next compile
window, in this order:** S341's landing by one agent (then `STAGES=clang tools/gate_extra.sh`, which completes
S340, and a full weekly `gate_extra`), then S102's phase 1 with B1, rebased onto `achesso`.

**S341 stopped at the owner's stop (DEC-344 (9)); ruled A, DEC-359.** Cause verified: `std::shuffle` draws 5696
rows under libc++ and 5719 under libstdc++. The tree's own Fisher-Yates over `mt19937`'s raw output is written in
`../chesso-s341` (branch `s341`, `739a537`, uncommitted, patch `.tuning/s341/s341_shuffle.patch` there); both
compilers then draw one population (5719 rows) and agree to every digit. On it DEC-356's pair reads 8.996e-6, red
under both; DEC-356's rule picks two other pairs, 8.308e-7 at 435 over 5721 rows. Options put to the owner: A, land
the shuffle and the rule's two pairs (margin 1.20 against 1.59; recommended); B, freeze libstdc++'s population as
about 600 KB of rows; C, leave it, S340 paused and the clang stage red. `tools/datagen.cpp`'s draw is left alone:
changing it would move every recorded corpus seed under GCC. S340 stays paused by S341.

**Findings, no step filed yet:** `adocs/data/S124_phase1_plants.patch` no longer applies on `achesso` since
`5048611` (the hunk at `scaled_taper`'s signature), so `S124_phase1_plants.sh` stops there; no ctest runs it
(DEC-171 filler; part A's tree regenerated its own copy). `.tuning/verify_fit.py`'s docstring still says 1171.
`test_datagen_repetition`'s precondition rests on six games and flips with the engine.

**Weekly `gate_extra`:** last `GATE-EXTRA-DONE` 2026-11-05; 2026-11-11's run failed its clang stage alone (S340,
S341), the other stages green.

## 2026-11-12 00:55: the candidate as built and checked

**S124's candidate is staged in `../chesso-s124p2` (HEAD `7214ce5`), not committed.** Delivery
`.tuning/coord/S124/S124_candidate.diff`, sha256 `ecca2b17...`, 38 files; under `src/` three array lines and a comment.
`chesso bench` 4707943 -> **4587846**. The step file there, "2026-11-11: phase 2b, the candidate", has every golden.

**Two owner's stops fired (DEC-344 (9)); nothing was moved for either.** The SPRT plays the staged tree in DEC-334's
form and the owner rules only on H1.
- Mate-carry ceiling `C_mate7_depth11`: 10 against 4 on S124's grid (one cell, stride 1 at 2000000 nodes, 10 of 39
  lines short). `test_mate_carry` is green at its landed budgets; S170's new budgets are not applied.
- `test_tuner_gradient`'s bound: 1.69336e-6 at parameter 1002, red. DEC-316's script answers no pair and CLAMP_PUSH's
  no push. B1 (S102's per-column step, with the owner) was not applied.

**Seven tests red at the candidate, the same in both builds: the gradient case and six fixtures written around the old
evaluation.** `test_engine` first-mate (KRR v K reports its mate at 12, the parent at 9), `test_evaluation` "removing a
piece" (mop-up's share past `POSITIONAL_ROOM`), `test_search`'s two planted-bound cases (600 and 500 around the old
585), `test_en_passant_key`'s precondition (-96 against < -200), `test_audit_design`'s first case, and
`test_datagen_repetition`'s precondition. Options and the agent's recommendation for each are in the step file under
"Reds left". **Not repaired before the verdict**: on H0 the bisection's parts read different reds. After an H1, one
agent repairs them, with the fast check's low (the new mop-up case's precondition `> 3` should read `>= 4`).

**Checked on the candidate, 2026-11-12:**
- Fast check, one Opus agent, read-only: nothing blocks the run. The paste equals the screen's fit and P1's final; no
  assertion removed but three re-added with their new values; the SPRT script's guards, markers and arithmetic hold.
  The gates were read on binaries 49 minutes older than `src/evaluation.cpp`'s last write, so `bench` is read again
  on the binary the script rebuilds.
- `STAGES="debug sanitize clang" tools/gate_extra.sh` (`.tuning/coord/S124/gate_extra_cand/`): each stage red on the
  known tests and on nothing else; no sanitizer report; clang compiles the candidate.
  `test_datagen_repetition` is green under clang's library, red under GCC's.
- Debug self-play (DEC-141), 8 games at 4+0.04: 0 `Assertion`, 0 disconnects; the Debug `bench` 4587846.
- Cost, `adocs/data/S124_cost_masks.sh` (`.tuning/coord/S124/cost_masks.log`), instructions, five interleaved runs,
  node counts the parent's on all four builds: **the candidate +1.969 % on `bench`, +1.955 % on `bench 16`**; the
  factor alone +1.112 %, mop-up alone +0.970 %. Spread under 1800 instructions in 1e10. Taken with a foreign load on
  the machine; the counts are per process and the spread says they held.

**The weekly `tools/gate_extra.sh` on `7214ce5` ended `GATE-EXTRA-FAILED: clang`, 2026-11-12 00:09**
(`.tuning/gate_extra_2026-11-11.log`). Prose, citations, debug, sanitize and perft ok. Clang with `-Werror` refuses
`mopup_terms` and `scaled_taper` as not needed while the family sits at its identity; every commit since phase 1's
landing on 2026-11-06 is so, the MacBook's build of them included. **S340 is filed**, filler (DEC-171), second in
Open: it lands when S124's SPRT releases the machine, whatever the verdict. Not fixed first, because the
pre-registered script holds REF's `src/` to the screened tree's byte for byte. The last `GATE-EXTRA-DONE` stays
2026-11-05; the next full run follows S340.

**S340's fix is landed, 01:20, and S340 is paused by S341.** `[[maybe_unused]]` on `mopup_terms` and
`scaled_taper`, `No functional change`: 61 of 61 in both gated builds, bench 4707943, `tools/search_bench.py`
identical at depths 9 and 12, both bisection shapes compile under clang. Clang now compiles the whole tree and reads
a red the two errors had hidden: `test_tuner_gradient`'s factor case, 4.70e-6 over 5696 rows under libc++ against
6.27e-7 over 5717 under GCC. Likely cause, unverified: `placements()` draws with `std::shuffle`, which each library
implements its own way. **S341 is filed in `plan_current/`**, filler, and starts after S124's verdict. The MacBook's
`ctest -L fast` reads that red until then.

**S339 and S342 are done (`plan_done/`), 01:45 and 02:05.** The mutation tool: a ctest row that did not run is no
kill and the baseline's are named; a malformed pair or entry of any shape is refused by name before the baseline; an
`unmeasured` row says why. Every red seen first, 40 cases, gate 61 of 61 in both builds each time, one fast check
each with nothing real. Two shapes known and left, no step filed, neither reachable from the list: a file whose own
`M` is not iterable, and an empty-string `id`.

**Next, in order:**
1. S124's verdict, as above.
2. S341 (which completes S340): the fast label green under clang's library.
3. S102's landing after the owner's ruling on B1, then its screen (phase 2).

## 2026-11-11 22:50: P1 kept mop-up; S338 done; S124's candidate was being built

**P1 ended 22:40, `S124-P1-KEPT`.** Mop-up `mopup_mg = {96, 149, 0}`, `mopup_eg = {15, 13, 6}`. Fresh starts
converted: head 759, the candidate 862 of 984, exact one-sided p 1.5e-23, no class the other way. KBNvK still
converts 63 of 184. The step file's "2026-11-11: P1's reading" has the table. Evidence in
`../chesso-s124spsa/.tuning/s124/p1/`.

**S124's candidate is F1, F2 and mop-up**: `endgame_scale 45 0 9 29 81 114 86 128 123 19 128 128 128` (K 1.3248,
`../chesso-s124p2/.tuning/s124/screen/fits/f1_f2/full`), F3 dropped by the guard.

**S338 is done (`plan_done/`), this commit.** `test_mutant_anchors` validates the 264 mutants against the tree in
0.1 s; a mutation run excludes it by label. Gate on the idle machine: 61 of 61 in both builds, format clean, bench
4707943. **S339 is filed**, filler: the mutation tool scores a skipped test as a kill, and two crashes.

**S102 phase 1: delivered, staged in `../chesso-s102p1`, not landed, waiting on the owner's ruling on B1.**
- Delivery A (`.tuning/coord/S102/S102_phase1_A.diff`, sha256 `1003329c...`): phase 1, the two fast-check lows fixed,
  PT08 re-anchored. Its one red is `test_tuner_gradient`'s clamp case, 1.29e-6 at 1211 against 1e-6, the owner's
  (DEC-344 (9), DEC-356).
- B1 (`S102_phase1_B1_delta.diff`, sha256 `2a2556d9...`): the finite-difference step scaled per column. Clamp case
  1.72e-7 with `CLAMP_PUSH` +50, gradient case x6.94 under its bound, every pair's script picks its pair, 18 of 18
  planted errors red. A plus the delta reproduces the staged tree. Readings: `adocs/data/S102_clamp_options.txt` and
  `S102_b1_reading.txt` in that worktree.
- At landing: rebase onto S124's candidate, two rows for `S102_clamp_options.*` in `adocs/data/README.md`, B1's text
  takes its DEC id, and `test_mutant_anchors` must read green there.

**For the owner, asked 2026-11-11, nothing blocks on it:** the drift point of 2026-11-01 read +293.62 +/- 17.15
against `1680439` before S101 and S122 landed; S267's gate needs 232 and the path to the mark was priced at 282.
`plan.md`'s "Where chesso stands" is stale on this. The question: read S267's gate and S152's standing gauntlet
(10+0.2, about 3.5 h) after S124 and S102 land, with S266 and S133 moved behind it, or keep the written order. The
coordinator recommends the early reading and continues on the written order until the owner rules (DEC-108 and
DEC-258 are the owner's).

**Disk:** 8.5 GB free at 18:45. `.tuning/s122` holds 22 GB, `.tuning/s082` 9.2 GB, `.tuning/coord` 5.5 GB.

**This file was cut on 2026-11-11.** It had grown to 8863 lines, past what a session can read at its start. The
entries before 2026-11-06 are in history: `git show 5489c25:adocs/status.md`. The Parked block is carried whole, below.

## 2026-11-06 18:15: HANDOVER for a fresh session (the owner shuts the machine down)

Nothing runs. S124's screen was stopped by the coordinator (SIGTERM to its process group) during F3's round 2, and the
S102 agent was stopped at a safe point. Everything below is on disk and survives the shutdown.

**S124 phase 2: the screen, stopped mid-F3.** Worktree `../chesso-s124p2`, branch `s124p2` at `c496403`, clean.
- **Never commit or reset in that worktree before the screen ends.** Its `tools` stage froze the binaries at
  `c496403`, and a resume refuses another HEAD.
- **F1 kept:** d +0.00368 against m 0.0000282. Guard -0.0339 +/- 0.0005. Cells 46 / 0 / 20.
- **F2 kept:** d +0.001851 against m 0.0000209 at K 1.3248, quarters 0.001829 to 0.001859. Guard -0.00686 +/- 0.00027.
  F2's fit: `endgame_scale 45 0 9 29 81 114 86 128 123 19 128 128 128`.
- **F3:** its full fit's round 1 is done (K refit 1.3274). Round 2 was stopped, and its partial `fit.log` has no `best:`,
  so a resume re-runs it. The five quarter fits have not started.
- **Resume:**
  ```
  cd /home/max/ws/chesso-s124p2
  nohup setsid -w nice -n 10 adocs/data/S124_screen.sh all >> .tuning/s124/screen/all.log 2>&1 & echo $!
  ```
  Leave the `cd` out of the backgrounded line, as written. `all` skips F1 and F2 (PART-OUTCOME read), reuses every
  decided fit and every round with `best:`. Watch for `S124-ALL-(DONE|FAILED)` with the four-exit loop, PID check,
  ceiling about 8 h. F3 needs 2 to 3 h.
- **Then P1:** mop-up's SPSA, about 4 h, ceiling 9 h. It runs from `../chesso-s124spsa`, reset to `54c892d` and built.
  The command is in the step file's "The coordinator's run". `--train-starts` is
  `../chesso-s124p2/.tuning/s124/screen/p0/starts.tsv`.
- **Then:** the cost (`S124_phase1_cost.sh` at the candidate), the candidate's paste, and one `{0, 5}` SPRT of the
  survivors (F1, F2, F3's if kept, mop-up if P1 keeps it). Budget 12 to 20 h: a night.

**S102 phase 1: paused** in `../chesso-s102p1`, branch `s102p1` at `42f2aa7`. Its work is staged, not committed.
- State and next steps: the step file's "2026-11-06: phase 1 paused for a shutdown" section, inside that worktree.
- WIP diff: `.tuning/coord/S102/S102_phase1_wip.diff`, with its sidecar.
- Built so far: the engine side at zero weights, with objdiff identical and bench 4707943, and the tuner layout
  1190 -> 1214. Still red: `test_eval_trace` (its coverage block is owed) and `test_tuner_gradient` (ten zero gradients).
- **For the coordinator's review:** the agent proposes ending the endgame factor case's non-vacuity loop at
  `ENDGAME_SCALE_END` rather than `PARAM_COUNT`, since S102's block now follows. It narrows a test's range: rule on
  it before it lands.
- A fresh agent resumes it from that section. It rebases if S124's candidate lands first.

**Done today, committed:**
- S124 phase 1 landed (`96b70fc`). DEC-355 and DEC-356 (the owner's) applied there; DEC-357 and DEC-358 (the
  coordinator's) are the screen's guard and P1's kept rule.
- S124 phase 2a (`c496403`) and P1's instrument (`54c892d`).
- Filler closed: S333, S334, S335, S336, S337.

**Machine notes:**
- Take a run's PID with `setsid -w` (`.moltke.local.md`).
- Disk was about 8 GB free at 18:10. The S102 worktree and the P1 scratch take more.
- A copy of S122's stamped preparation records is in `.tuning/s336/prepared_stamped_backup/`.

## 2026-11-06 18:10: S337 done; S102 phase 1 started behind S124's screen

- **S337 is done** (`ef866de`). The filler queue is empty.
- **Running: S124's screen**, PID 499381, on F2.
- **Running: S102 phase 1**, one Opus 5.5 agent in `../chesso-s102p1` (branch `s102p1`). It builds the family at its
  identity under DEC-351. No fit or match. If S124's candidate lands first, it rebases.
- **P1 waits for the screen:** worktree `../chesso-s124spsa`, built at `54c892d`.
- **Disk:** 8.3 GB free after removing today's closed steps' smoke scratch (about 1 GB). The S102 agent stops under 5 GB.

## 2026-11-06 17:40: S336 done; S124's screen on F2; P1 waits for the screen

**S336 is done (`plan_done/`), this commit.** Later stages' records drop when an earlier stage makes its output, and
`seeds` passes on the real tree. A copy of the stamped preparation's 13 small records is in
`.tuning/s336/prepared_stamped_backup/`, with SHA256SUMS.

**P1's instrument is landed (`54c892d`).** Its run worktree is `../chesso-s124spsa`, reset to `54c892d` and built. It
runs after the screen (about 4 h, ceiling 9 h): the command is in the step file's "The coordinator's run".

**S337 done** (this commit). The filler queue is empty: S124 is the only open step ahead.

## 2026-11-06 16:40: S335 done; S124's F1 kept, the screen on F2; P1's instrument landing

**S335 is done (`plan_done/`), this commit.** The merge's count stands as booked (DEC-296). `read` refuses a bad field on
one line, and the interrupted-merge check tells before the rename from after it.

**S124's screen, F1 kept** (16:15): d +0.00368 against m 0.0000282 over five quarters, at K refit 1.2647.
- The guard passes: the tablebase-labelled loss moves -0.0339 +/- 0.0005.
- Fitted `endgame_scale` cells: P=0 d<=0 46, P=0 d=1 0, OCB_PURE P<=2 20 (128 the identity).
- The screen runs on with F2, then F3.

**P1's instrument** (mop-up SPSA, option (b)), one fast check, DEC-358 its kept rule. It lands next. It runs about 4 h
after the screen, from a worktree at its commit.

## 2026-11-06 15:45: S334 done; S124's screen on F1; P1's instrument being built

**S334 is done (`plan_done/`), this commit.** The ledger's S122 row reads "the king safety family" through
`tools/ledger_overrides.tsv`. The gate ran 60 of 60 in both builds with the screen paused for 6 min (SIGSTOP/SIGCONT on
its process group), because under its load `test_tuner_gradient_plants_threats` passes its 60 s clock only unloaded.
Filed: S337 for the four other garbled rows.

**P0 on head** (the screen's reading): 854 of 1126 starts converted, 0.758. KQvK 200/200, KRNvK 190/200, KRBvK 183/200,
KBBvK 102/126, KRvK 158/200, **KBNvK 21/200** (fifty 171, stalemate 8). So P1 runs.
- Its instrument, option (b), is being built by an Opus 5.5 agent in `../chesso-s124spsa` (branch `s124p1spsa`): SPSA
  that rebuilds per point, no `src/` or UCI change.
- The coordinator runs P1 after the screen.

## 2026-11-06 14:45: S124's screen running; phase 2a landed (`c496403`)

**Running: `S124_screen.sh all`**, started 14:44 from `../chesso-s124p2` (branch `s124p2` at `c496403`, clean). Corpus
read from the main tree by path, so main-tree commits do not void it.
- PID 499381, in its own session, nice 10. Log `../chesso-s124p2/.tuning/s124/screen/all.log`, OUT beside it.
- Stages: locate, tools, identity, k, guard, p0, then parts F1, F2, F3. Typical 6 to 9 h, worst about 30 h a part.
- Watchers armed: one to P0's marker (2 h ceiling), one to `S124-ALL-(DONE|FAILED)` (24 h ceiling). Each exits on
  its marker, a failure marker, the PID's death, or its ceiling.
- Taken while S334, S335 and S336 are open (DEC-171). None reaches the screen: it calls neither `ledger.py`, nor the
  merge, nor `seeds`.
- **Do not reset or commit in `../chesso-s124p2` until the marker**: its `tools` stage froze the binaries at `c496403`.

**Landed: phase 2a** (`c496403`). `feature_audit` reads a local rank of exactly 1142 of 1190. The screen and P0 carry
DEC-357's guard. Two fast checks were run: the first found a blocker, ruled by DEC-357; every finding is fixed.

**Next:** S334 behind the screen, then S335 and S336. If P0 shows non-conversion, mop-up's SPSA instrument, option (b),
is built behind the screen as well.

## 2026-11-06: S124 phase 2a built, its fast check's blocker ruled (DEC-357), fixes in progress

- **Phase 2a delivered** in `../chesso-s124p2` (staged, `.tuning/coord/S124/S124_phase2a.diff`):
  - `feature_audit`'s local rank reads rank exactly 1142 of 1190 at the shipped point, nullity 48, every one accounted for;
  - the screen `S124_screen.sh` and P0's `S124_p0.py`;
  - preconditions on S122's corpus: OCB_PURE P<=2 on 2438 games, so no stop before F1. K at the identity is 1.2171.
- **The fast check's blocker:** the tablebase guard read each vector at its own K, so K alone refused an inert part.
  DEC-357 rules one common K, the part's decided K, with K_0 printed beside. Five lows are being fixed with it.
- **P0's smoke:** 3 and 5 of 12 starts failed to convert (KBNvK among them), so mop-up's SPSA instrument is likely
  needed. Option (b), a driver that rebuilds per point, is recommended, not built.
- **Then:** land phase 2a, run the screen from its own worktree (corpus read from the main tree by path), so main-tree
  commits stay free and S334, S335 and S336 run behind it.

## 2026-11-06: S333 done; next S124 phase 2, the filler behind it

**S333 is done (`plan_done/`), this commit.** Every record of S122's preparation names its pool; `verify` refuses a
pool written before S331; `adopt` stamped `.tuning/s122/prepared/` in place after checking it, K 1.2302 as on record
(old records in `.tuning/s333/prepared_backup/`). One fast check, its real finding fixed. Filed: S336, its two leftovers.

**Order changed by the coordinator:** S124 phase 2 is first in Open, and S334, S335 and S336 run behind it as filler
(DEC-171), one at a time, while its screen holds the machine.

**Machine note:** plain `nohup setsid ... &` gives a dead `$!` under the harness's job control; `.moltke.local.md` and
the watcher recipe now use `setsid -w`.

## 2026-11-06: S124 phase 1 landed at the identity; next S333

**S124 phase 1 is in the tree** (this commit), `No functional change`, bench 4707943 in both builds.
- The owner ruled RED 1: option A, DEC-356. The factor gradient case takes DEC-316's pair, 6.27485e-7 at 739 (x1.59).
- DEC-355 is implemented in the tighter signed form the fast check asked for: each row's taperings' loss
  |smooth - exact - C|, C the curve's signed residual, against the taperings' bound alone. 0 rows past it on 6226944,
  shipped and forced; plants 9 and 10 red; a 1e-6 margin over 69/24 (`LATTICE_MARGIN`).
- Goldens re-derived under dated rule amendments: `cell_truncation_positions` (one hit, 2.906576) and
  `truncation_positions` (phases 5, 11, 17, 23 at 2.875).
- Gate: 59 of 59 in `build/` and `build-tune/`, format clean.
- S124 stays in `plan_current/`. Phase 2 needs `feature_audit`'s local rank first, then the screen at K refit (DEC-352).
- Removed `../chesso-s124p1b` (every blob in history; README and the step file are the merged versions) and
  `../chesso-s124p1` (its staged diff equals `.tuning/coord/S124/S124_phase1.diff`, `c3c8f2d2...`), branches too. Free 12 GB.

**Running: S333**, one Opus 5.5 agent in the main tree, no `src/`. Then S334, S335, then S124 phase 2.

## Parked (human memory, carried forward whole on 2026-11-11)

- Parked:
  - **A full mutation pass over `tools/mutants/` on the current tree, a night
    job (2026-09-22):** S188's 34-mutant pass found S097's E21 unpinned by the
    deeper tree -- its mined row stopped separating the guard-dropped build
    -- and the pass covered only the X and E prefixes, so every other mined
    row and every older guard is unproved on a tree that has moved three
    times since it was killed. 128 mutants at about 240 s each is 8.5 h;
    schedule it for a night the machine has no run, or fold it into
    `tools/gate_extra.sh`'s weekly run as a sixth stage if the tool learns to
    run in the background of nothing. The two mined-row mutants outside S188's
    pass (S095's J row, S230's R01) are re-proved targeted before S188 lands.
  - ~~**S132's question for the owner, 2026-09-21**~~ **decided 2026-09-22 by
    the owner, DEC-229: a dedicated confirmation at 32+0.32, the same pair,
    capped at one night, run when S188's SPRT frees the machine.** The
    question as it was put: the node-fraction time manager read H1 at 8+0.08
    (`Elo 16.28 +/- 8.47`); its constants are census seeds at the playing
    control. Does it get one confirmation at a second control before they are
    called shipped -- a 40+0.4-class run of its own (about 3 h 45 m at the
    block boundary's 534 games an hour for 1000 pairs, or a full `{0, 5}`
    night), or folded into S152's rated run at the list's own control
    (DEC-108)? The reason is S085's: an SPSA'd time manager once measured
    +23.8 at 20+0.2 and -22.9 at 10+0.1, and every published node-TM patch
    the step read was verified at two to four controls. **Coordinator's
    recommendation: fold it into the next block boundary's longer-control
    reading (DEC-202, 1000 pairs at 32+0.32) rather than spend a night now**
    -- that reading is already owed, it runs the whole tree at the second
    control, and a time-manager regression there would show as the boundary
    drift it is designed to catch; a dedicated run is bought only if that
    reading moves. S127 excludes the three from any lane at a control the
    verification does not share either way.
  - ~~pixello's two test sounds~~ **closed 2026-09-13 by DEC-207**: the
    submodule leaves the branch with S227.
  - ~~**Three findings filed by S195, none of them planned.**~~ **Closed
    2026-09-11, DEC-184:** the `ucinewgame` and `nodes` sentences go to
    S210; `command_bench`'s per-position `reset_for_new_game()` is accepted
    and kept -- it is what makes the signature independent of position order.
  - ~~**Calibrate the harness on the workstation.**~~ **Taken 2026-09-08 as
    S198's A/A and retired**: 1000 fixed rounds, 0 forfeits, pair variance
    0.2430 +/- 0.0154 inside S105's band at `z = +0.16`, 2277 games an hour.
    The next machine change owes the next one under DEC-143.
  - ~~**The three lows of the 2026-09-04 audit re-run still wait on the
    owner.**~~ **Closed 2026-09-11, DEC-181:** F01 was already S210's; F02 and
    F03 fold into it, and the report's `Status:` lines say `planned`.
  - **HANDOVER TO THE MACBOOK, 2026-08-23. Discharged 2026-08-27 -- kept for
    what it explains, not as a thing to do.**

    **The check passed to the node.** `search_bench` at depth 9 gives
    121512 / 800769 / 62907 and at depth 12 gives 639228 / 3430710 / 367858,
    best moves `c3d5` / `e2a6` / `d7c8q` at both, exactly as predicted below.
    `build_lmr_table()`'s `log` was the stated portability exposure and Apple's
    `log` does not move the tree, so every deterministic figure this repository
    records is valid here as written and nothing was regenerated. Throughput in
    games per hour was still unmeasured when this was written and is not any
    more: **2700 games/h on 8 threads at 8+0.08**, from S024's run 3, which is
    the one thing those aborted runs did buy. `.moltke.local.md` is written.
    The commits were pushed. What the move did break was two things the
    handover did not predict, both found by running the check: the tree did not
    compile under Apple clang's `-Werror`, and `fastchess.sh` could not complete
    a run under bash 3.2 -- **S167** is both, and until it landed no SPRT could
    have been taken here at all.

    The original text follows, because its reasoning about which figures carry
    and which do not is the standing rule, not a one-off.

    **S203 moved these numbers on 2026-09-08 and the check still works, with
    the new set.** Redrawing the Zobrist keys changes which positions share a
    transposition-table slot, so the counts move once by design; the values
    below are what the engine gave until that step, and from it on they are
    **121530 / 801481 / 72924** at depth 9 and **636677 / 3520847 / 494098** at
    depth 12, best moves unchanged. `adocs/specs.md` under INV-6 carries the
    current pair and is the one to read. The original text follows unedited,
    because what it says about which figures carry across a machine and which do
    not is the standing rule.

    **Start here, and it takes ten seconds.** Build, then run
    `python3 tools/search_bench.py ./build/src/chesso 9` and the same at 12.
    Expect **121512 / 800769 / 62907** at depth 9 and
    **639228 / 3430710 / 367858** at depth 12, best moves `c3d5` / `e2a6` /
    `d7c8q` at both, exactly. If they match, every deterministic figure this
    repository records is valid on the MacBook **as written**, and nothing needs
    regenerating. If they do not match, stop and read the next paragraph before
    trusting any node count in any document.

    **Why that check and not a re-baseline.** The numbers here fall into two
    classes and only one of them is machine-bound. *Deterministic*: node counts,
    best moves, perft, the reach counts, the counter tallies. At a fixed depth
    with `Threads=1` these are properties of the algorithm and not of the
    machine, so they carry across unchanged -- which is why one comparison
    confirms the whole class instead of re-measuring it. *Time-based*: nps
    ratios, games per hour, Elo verdicts, the CCRL estimate. Those cannot be
    carried and **do not need regenerating either**: DEC-049 already decides it
    -- comparability is a property of a (machine, compiler) pair, and the
    TOOLCHAIN.md warning "bites only when a figure is carried across machines".
    Every such figure stays attributed to the machine that produced it and
    remains valid as that. No re-run makes S108 more honest than it is.

    **The one thing that could break the deterministic class, stated so the
    check has a purpose.** `build_lmr_table()` at `src/search.cpp:102` is the
    engine's only floating-point path: `(LMR_BASE / 100.0) + log(depth) *
    log(move_number) / (LMR_DIVISOR / 100.0)`, truncated to `uint8_t`. glibc's
    `log` and Apple's are not bit-identical, and a 1-ULP difference where that
    expression sits just under an integer flips one reduction by a ply, which
    moves the tree and every node count with it. That is the entire portability
    exposure and the search_bench comparison is what detects it. If it fires,
    the fix is not to re-measure the documents: it is a decision about whether
    the table is built from a portable integer approximation instead, and it
    would be the first decision taken on the MacBook.

    **The only figure the MacBook actually lacks is throughput**, games per hour
    at `8+0.08`, needed for scheduling and nothing else. It arrives free from
    the first hour of the next real SPRT -- do not spend a dedicated calibration
    run on it. This machine did 2340 games/h on 12 threads for comparison.

    **`.moltke.local.md` does not travel and the MacBook has none.** It is
    machine-local and uncommitted by design, so write a fresh one there before
    measuring anything: the tool paths, the core count, the concurrency default
    and the compiler are all different. `TOOLCHAIN.md` is macOS throughout and
    is *correct* there while being stale here, which is the reverse of the
    situation its own Open note describes -- so on the MacBook TOOLCHAIN.md
    becomes the reliable document and `.moltke.local.md`'s Linux notes are what
    is gone.

    **What does not survive the move at all.** `.tuning/` is 1.4 GB and
    gitignored: `selfplay_v2.tsv` is 683 MB and regenerable at the cost of a
    night, and the five fit scripts are **32 KB in total** -- `anchors.py` 16 K,
    `apply_fit.py`, `verify_fit.py`, `reanchor.py`, `diff_fit.py` 4 K each.
    `anchors.py` is still the only executable record of how ten pinned test
    values are derived, including the quiescence composite no evaluation model
    can produce. **Answered on 2026-09-10:** all five have been tracked since
    `c56ab41` and S192 moved that one out of `.tuning/` altogether, to
    `adocs/data/S192_anchors.py`. The corpus is what still does not survive a
    move.
    `.ref-builds/` is 2.2 GB of gitignored worktrees and is worth nothing --
    `fastchess.sh` rebuilds them on demand.

    **The commits must be pushed before the machine goes down.** The GIT rule
    is that the agent never pushes. At the time of writing `achesso` is
    ahead of `origin/achesso` by three: `bbbd9f4` (DEC-108), `3b39e5a` (S108's
    hoist) and S108's completing commit. Unpushed, the MacBook sees a branch
    that ends at `77ecb6f` and none of S108 exists.

    **Where the work stands.** **S108 is complete.** H1 accepted at `elo0=-5 elo1=0` in 12774 games and 5 h 26 m against `bbbd9f4`, `Elo 2.28 +/- 4.40`, `LLR 2.98`, 0 forfeits -- a regression of 5 nElo or more excluded (**3.64 logistic Elo** at this run's own `nElo 3.13` against `Elo 2.28`; the bounds are normalized Elo, S157), no gain claimed. The engine now computes a static evaluation at every non-check main-search node and the table entry carries it, which is the input S109 reads. The next step in plan.md order is
    **S024**, continuation history -- not S109. It is play-altering and owes an
    SPRT, so it is the step that wants the throughput figure above, and it is
    the one to start with on the MacBook once the search_bench check above has
    passed. **S109 sits behind it** and carries the layer S108 deferred -- a
    direction-certified table score as a pruning margin's input, written up in
    its step file under `## Inherited from S108` -- so that decision is waiting
    where the step that takes it will be read, not here.
  - ~~**Nothing checks that the two copies of the completion gate agree.**~~
    **Closed 2026-09-11, DEC-184:** a `--gate` mode in
    `tools/plan_prose_check.py`, registered in the fast suite; S214.
  - **The gitignored-evidence exposure was real and S024's share of it is
    discharged, DEC-111.** This item used to say `.tuning/` held the only copy
    of S024's aborted run and that it would die with the machine. It would
    have. All of it now sits on branch `s024_mac_attempt` under
    `adocs/data/S024_mac_attempt/`, gzipped, with digests and a README: both
    PGNs, the three run logs, the fastchess log, the resume config and the
    resume script. The exposure itself is not discharged -- `.tuning/` is still
    gitignored and still holds the corpus and the fit scripts the item below
    describes, which are the larger stakes. What changed is that the pattern
    has a worked example now: a branch nobody merges is a cheap place to put
    evidence that must outlive a machine.
  - ~~**A fourth question, from S085's run: what should `RFP_MIN_PLY`'s
    declared minimum be?**~~ **Closed before 2026-09-11 and only now
    removed:** S142 set the floor to 2, the measured one, and S148 re-decided
    the ceiling by SPRT and kept 15; `src/search_params.hpp` carries both
    with their reasons.
  - ~~**Three questions banked for the owner while working overnight,
    2026-08-20.**~~ **Closed 2026-09-11:** (1) the enrichment pass is DEC-184's
    item 7, continuing as filler; (2) S085's goal line is history in
    `plan_done/` and its stamp carries the deviation; (3) the re-measurement
    of deferred numbers was S184.
  - **The enrichment pass continues as filler, DEC-184 (2026-09-11).** Two
    passes have run: the 2026-08-19 research sections (`## Technical details
    (SOTA research`, stopped at S120 by the owner on 2026-08-20) and the
    2026-09-05 implementation guides (DEC-145, twenty instrument-lane files).
    **Snapshot 2026-09-11: 37 of the 59 pending files carry neither**, and the
    recipe is self-updating -- a file with neither section is one
    `grep -L` away. Under the 2026-09-11 delegation the pass continues one
    file at a time as a step nears the top of the Open list, agent-only,
    owning no run and blocking none; it is not a plan step. The scope
    concerns earlier sections flagged are resolved: S097's Lynx banding by
    S181 and DEC-176, S109's LMP exemption by DEC-180.
  - ~~**The 2026-08-16 plan_review findings are planned, not closed, and
    closing them needs a re-run.**~~ **Closed:** the 2026-09-04 plan review
    re-assessed all ten -- nine closed, F08 accepted at DEC-062 -- under its
    "Verdicts on prior findings". Removed 2026-09-11.
  - ~~**The corpus is gitignored and does not survive a machine move.**~~
    **Closed 2026-09-11, DEC-183:** it stays gitignored and is archived with
    its recipe at `/home/max/Synckeeper/chesso_selfplay_v2_corpus_2026-09-11.tar.xz`
    (91999956 bytes, sha256 in the DEC and beside the file); the TSV's digest
    was verified by streaming it back out of the archive. The fit scripts were
    already tracked (S192). A new corpus -- S082, S083 -- gets the same
    treatment in its stamp.
  - **DEC-033's ordering conclusion is superseded by DEC-081; its measurement
    is not.** 160 expensive moves re-asked at 16 times the search removed 24.1 %
    of the error and left 95 of 160 unchanged, and that is still true. What it
    priced was *nodes*, and sixteen times the nodes is about four plies in this
    tree: measured 2026-08-19, chesso reaches depth 12 on 1448572 nodes where
    Stockfish reaches depth 15 to 16 on 158837. So the evaluation was the
    binding constraint in 2026-08 — S028 at +188.74 and S065 at +21.10 are that
    cashed — and the tree shape is the constraint now. The search block leads
    the evaluation block. S019 is still retired.
  - **S015's quiescence SEE pruning has never been re-measured.** It returned
    0 Elo when `see()` cost 12.1 % more than it does now, so the same feature is
    a cheaper trade today than when it was judged. Folded into S022 rather than
    given its own step.
  - **S013's LMR SPRT was never formally concluded.** Killed at 96 % LLR,
    +129.2 +/- 33.8 over 183 games. The trend was unambiguous and the machine was
    needed elsewhere. Nothing depends on closing it; recorded so nobody reads
    "passed" into a run that was stopped.
  - **Measurement capacity is still the binding constraint, and S105 bought
    less than it was priced at.** Landed 2026-08-20: `tc=8+0.08`, `Hash=16`
    (DEC-088, not DEC-083's 128), `UHO_Lichess_4852_v1.epd`, all 12 threads of
    the DEC-049 machine. **Measured x1.67, 23.1 to 38.7 games a minute**,
    against the x3 DEC-083 predicted — x1.41 from the control and x1.20 from
    shorter games. **The unbalanced book bought nothing at the pair level**
    (variance ratio 1.022) and Pohl's 45 % draw floor is unreachable at this
    strength: the *balanced* book measured 40.3 % draws. It is kept on the
    x1.20 and on DEC-083, and whether to keep it is the owner's to revisit —
    the argument is in `adocs/data/S105_calibration_pairs.txt` and
    `adocs/plan_done/S105_sprt_harness_regime.md`. Find the source paragraph in
    `specs.md` under "Open items" by the phrase "Measurement capacity is the
    binding constraint" — this item carried a line range into that file three
    times and it was stale all three times, which is why it is a phrase now.
    A verdict that stops early is cheaper — S033's took 44 m 10 s for 1012
    games — and one that goes the distance costs the full window. Nothing else
    is measured while a match runs, and data generation and fits compete for the
    same machine.
    **The book question is closed 2026-09-12, DEC-182, DEC-189, DEC-190:**
    S219 measured four CC0 books and the harness plays the balanced
    `noob_3moves.epd`; the A/A on it read 2110 games an hour and pair variance
    0.2905 +/- 0.0184, the band every later A/A on this book is read against.
    The x1.20 the unbalanced book bought in game length is given back (114
    plies a game against 102), and the balanced book gives 1.13x the score for
    the same strength difference; a verdict costs what it did, +/- 12 %.
  - **The bounds decide whether a night buys a verdict at all, DEC-063.** S068
    measured one constant twice with the same binaries: `elo0=0 elo1=5` ran
    6 h 36 m over 9036 games and returned nothing, `elo0=-5 elo1=5` returned
    H1 in 1 h 41 m over 2312. Both at 1371 games/h, so the cost of a verdict is
    set by the hypothesis pair and not only by the hardware. Not parked as work:
    it is a rule, and the pending steps it constrains are S021, S023, S024 and
    S026.
  - **Steps S001 to S016 were retro-stamped at moltke adoption**, not completed
    under the workflow. Their measurements are transcribed from the commits and
    from the two plan documents they replace (DEC-027). Treat their `done:`
    stamps as provenance, not as evidence that any completion gate ran.
  - ~~**The `info` line is UCI surface that the golden guard does not
    cover.**~~ **Closed 2026-09-11, DEC-184:** a golden over the field set,
    values excluded, joins `test_uci_surface` in S213.
  - ~~**The tuner's last `--only` group runs to `PARAM_COUNT`, and that is a
    blind spot S041's test cannot cover.**~~ **Accepted 2026-09-11 as to
    structure, DEC-184:** the precondition that does fire gets a message
    naming what it detects, in S214; the group table stays as it is.
  - **NNUE is deferred and S029 is parked, DEC-054.** The owner's decision:
    strength comes from search and from the hand-crafted evaluation instead.
    Parked is not retired — `plan_todo/S029_nnue.md` is kept whole, its id is
    not reused, and its plan.md entry moved to the end of the pending order
    marked parked, so nothing derives it as the next step. Resuming it is a
    decision, not a drift. The standard search machinery that used to be parked
    beside it is no longer: **DEC-071 is the decision that was missing**, and
    the 2026-08-19 review (DEC-081 to DEC-086) is what ordered it — a search
    block that leads, an evaluation block that follows it, and one step, S109,
    where four pruning rules that are inert apart are measured together.
    **Reaffirmed by the owner on 2026-09-11, DEC-179**, after S183 put the
    whole hand-crafted list at 2658 to 2817: the mark is reached without a
    network, the list is extended (S217), and S029 is un-parked by a decision
    taken when S152 reads the mark -- not before, and not by arithmetic.
