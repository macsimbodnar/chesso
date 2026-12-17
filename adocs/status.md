# Status

The view `AGENTS.md` describes: the newest close, what is in progress, next and blocked, the questions open to the
owner, the machine notes in force, and Parked. Rewritten by hand at the end of any turn that changed plan state. The
filesystem beats it: on disagreement `plan_current/` wins. Nothing generates it (DEC-109).

**Its history is in git, not here** (DEC-409 (1), S432): every older dated section and every closed Parked item is
read with `git log -p -- adocs/status.md`; the last whole copy before the cut is `git show a68d02b9:adocs/status.md`.

Updated: 2026-12-17, by hand, at S409's close.

## Last close: 2026-12-17 17:24, S409

- **S409 closed** (`plan_done/S409_*`): the weekly check has a seventh stage, `portable`, that builds the release for
  processors without FMA and runs every fast test on it: 121 of 121 green.
- **Before it, 2026-12-17:** S451, S363, S355, S427, S378, S361, S356, S425, S468, S377, S371, S465, S464, S430, S463,
  S424, S395, S399, S365 and S455, each in its `plan_done/` file; the older ones are in `git log`. Two things to know:
  a commit that moves a step or adds a decision regenerates `adocs/register.md` (S438), and S393's test is Linux only,
  so the MacBook's gate lists one entry as skipped.

## In progress

- **S426**, the game-phase weights: the neutral change is in the tree (`eb042c43`) and the match is pre-registered
  (`adocs/data/S426_sprt.sh`, DEC-447): one SPRT of 12 to 20 hours decides the weights. The match waits for Q1, since S457's fit was made under today's weights.
- **S385**, the provenance audit before the version: (1) to (5) read at `7f54092`; (6) is owed at the commit S392
  names.
- **S435**, `DEV_MANUAL.md` rewritten in the order a newcomer works, without per-step history (DEC-409 (2)): part one
  of four is in the tree, the head, Build, Format and the code rules; then Test; Measure, Play, Rate; Tune, Tools.
- **S403**, the gate on the MacBook's bash 3.2: owes items (13), S420's form and times, (14), `test_tuner_gradient`
  in Debug and Release on a tree holding S422, and (15), `test_ledger`'s time for S458. All need a day session on the
  MacBook.

## Next

- **On the machine:** S426's match, at night, after the answer to Q1. The harness batch
  has ended with S451 (DEC-448), and its one 1000-game A/A passed on 2026-12-17, all five clauses
  (`adocs/data/S451_batch_aa.txt`): a verdict may be taken on these scripts.
- **Agent work:** part III's clean-up in the Open list's order, S439 first.
- **Next free ids:** S469 and DEC-449. DEC-425 to DEC-439 stay
  unallocated (DEC-442).

## Blocked

- **S457** waits for the owner's answer to Q1.
- **S403** waits for a day session on the MacBook, after the owner's push; S458's first reading waits for the same
  session.
- **S454** stands still on its own stop rule until the answer to Q7; S441 and the refactor's later
  steps wait for it.
- **S447 and S448** start only on the owner's word at S446's checkpoint (DEC-408); **S437** lands only on his yes
  over its diff (DEC-409 (3)).

## Open questions for the owner

Each question stands alone: why it is asked, what each answer means and costs, the recommendation first. The ids in
brackets are for the record only. None of them stops the work in front of the machine.

### Open now

**Q1. The second refit of the evaluation (S457): play it before the release, carry it to phase three, or drop
it?** Put to you on 2026-12-12 and on 2026-12-16, not answered.
- *Recommended: play it now, before the release* (the coordinator's). It is already fitted, its gain on held-out
  positions is nine times the threshold fixed in advance, and it costs about a day of machine time before the
  release is rated, so a real gain would show in version 1.0.0's rating.
- *Why it is asked:* when the refit of 2026-12-11 closed, the same fit was run once more on every usable position of
  the same games, about 110 a game instead of 46. On positions kept out of the fit it predicts game results better
  than the refit that shipped. A prediction score is not playing strength: only games decide that. You ruled that
  the refit is the release's only strength work [DEC-392 (1)], and the plan written on that ruling puts the next fit
  of the hand-written evaluation in phase three [DEC-394 (4)]; playing this one now changes both, so the choice is
  yours.
- *(a) Play it now:* guard games, then one match decided by the statistical test the project uses for every change
  (SPRT) against today's engine. Machine time to the verdict 6.3 / 18.4 / 27.4 hours (low / middle / high), and on
  a win 2.7 / 6.7 / 9.8 more to land it and take the two drift readings. The release waits that long. A loss or no
  verdict changes nothing and is recorded as a zero.
- *(b) Carry it to phase three:* nothing is played now and the release is unchanged; the fit is judged again on the
  network engine, where a hand-written evaluation may matter less. One more choice then, about what only this step
  holds on disk: S126's run folder, 3.52 GB today, held whole while S457 is open [`S358_hold.tsv`], the fit's own
  outputs 1.10 GB of it [DEC-444 (5)], stays until then, or is archived to your folder and removed. S083's 494 MB
  corpus, which the step also reads, is held by S083's own record [DEC-372 (4)] and stays whatever you choose.
- *(c) Drop it:* the finding stays recorded, nothing more is done, and S126's 3.52 GB can go after archiving;
  S083's corpus stays.
- *What (b) and (c) leave unmeasured:* whether the denser fit plays stronger.
- *New on 2026-12-17, why the answer is wanted before the next long match:* S426 changes how much each piece counts in
  the passage from middlegame to endgame, and its match takes 12 to 20 hours, one night. The fit of S457 was made with
  today's weights, so if you choose (a) it has to be played first; played after S426 it would have to be fitted again.

**Q2. May the old worktree `chesso-s126r` and its branch `s126r` be removed?** Asked on 2026-12-16, not answered.
- *Recommended: yes, remove both.*
- *Why it is asked:* a worktree is a second checkout beside the main one; this one also holds a nested build of a
  reference engine. It holds drafts from before the route the refit finally landed by (route 4, DEC-406), and those
  drafts are in no commit. The coordinator may remove a step's own worktree at its close, but not one that holds
  text no commit has, so it waits for your word. The coordinator has saved the drafts under `.tuning/` first.
- *(a) Remove:* the disk is freed; the drafts survive only as that saved copy, on this machine. Nothing of them is a
  recorded result.
- *(b) Keep:* costs the disk space and nothing else.

**Q3. How should the two machines give out step and decision numbers?** Open since 2026-12-11 [DEC-442].
- *Recommended: (a)* (the coordinator's).
- *Why it is asked:* every plan step and decision has a number that is never reused. On 2026-12-11 the MacBook and
  the workstation both gave out S440, because numbers given out on one machine are invisible to the other until you
  push and pull. The ranges agreed by word [DEC-440 (6)] did not hold. DEC-442 repaired that one clash by renaming
  the workstation's step to S454; the rule for the next time is yours.
- *(a) Only the workstation gives out numbers:* work on the MacBook runs under steps already numbered, and anything
  new found there is written as a draft without a number and numbered at the merge. Costs one line in the Mac's
  briefs, and a renumbering at each merge: a decision taken on the MacBook, as DEC-440 and DEC-441 were, is cited
  by its draft name in that commit and renumbered at the merge, every citation of it edited with it.
- *(b) A separate block for the MacBook* (for example S900 and DEC-900 upward): no clash, but the numbers run out of
  order, and the rule "a new id is one more than the highest" in `AGENTS.md` would need amending.
- *(c) Push and pull before every session on the other machine:* no rule changes, but it rests on remembering; the
  clash of 2026-12-11 is what forgetting costs (a decision and a rename).

**Q4. The format checker's pinned version: `clang-format.sh` pins 23, and both machines run 22.** Open since
2026-12-11 [DEC-440, DEC-146, DEC-110].
- *Recommended: (a), pin 22.*
- *Why it is asked:* the code formatter can format differently from one major version to the next, so the gate pins
  one, 23, chosen on the MacBook when 23 was current there. The workstation's package source offers 22 at most, and
  since 2026-12-11 the MacBook runs 22 too, so both run 22 by an override and no machine runs the pinned 23. The two
  versions already differ on this tree: 23 formats three lines of `src/data_structures.hpp` (the `tt_cluster_t`
  structure) differently from 22, and no setting of 23 restores them without reformatting other code
  [DEC-440 (5), S403's R9]. So the format check under the pinned 23 is red today; only the override keeps it green.
- *(a) Pin 22:* one small step edits the script, its test and the documents that name 23; the overrides go away and
  the pin names what both machines run.
- *(b) Keep 23:* the three lines are reformatted to 23's layout, 23 is installed on the workstation from a source
  outside Ubuntu's repository (LLVM's own packages, or a build from source), and the MacBook goes back to 23. You
  turned down reformatting to 23 on 2026-12-11, because the workstation's 22 could then refuse it unseen
  [DEC-440 (5)].
- *(c) Leave it:* nothing to do now; both machines keep the override, and the pin names a version under which the
  check is already red, so anyone who runs it without the override reads a red that is not a defect.

**Q5. The rewrite of `AGENTS.md` and `CLAUDE.md` (S437): may it be committed?** Sent to you on 2026-12-17 as one page in
Italian with the two exact diffs; nothing is committed.
- *Recommended: yes to part one whole, and yes to each of the three proposals.*
- *Why it is asked:* you asked to see the diff first [DEC-409 (3)]. Part one holds only what you had already ruled: the
  false statements fixed, each rule stated once, the stories inside the rules cut to their decision.
- *Part one:* yes to all of it, or name the rows to leave out. Your phrases on code style are quoted as you wrote them,
  slips of the keyboard included; say if they are to be corrected.
- *Proposals, each lands only on a yes that names it:* (1) the rule against starting a timed match on battery also says
  how to check on Linux; (2) a paragraph of a manual that went stale is rewritten, never extended below; (3) a decision
  that changes another says so in words the generated register can read.
- *On a no:* the two files stay as they are for that row or proposal, the false statements included.

**Q6. May thirteen finished run folders under `.tuning/` be removed, 2.15 GB?** Sent to you on 2026-12-17 as one page in
Italian.
- *Recommended: yes to all thirteen.*
- *Why it is asked:* you ruled their readings finished and kept the removal for a second word, on the list itself
  [DEC-414, DEC-401 (2)]. Ten (1593 MB) the table now releases by your ruling. Three (562 MB: S152's gauntlet, its second
  frame, S375's extension) it still holds, because S348's replay read their games after you ruled; that replay is done
  and its output is committed, but a ruling on it is yours.
- *Yes:* S439 removes them after a fresh check that the archive holds every file. Each comes back in minutes with the
  command the list gives; 15 binaries of S263's folder do not, and are rebuilt from the commit.
- *Yes to the ten only:* the three stay. *No:* nothing is removed, and the disk keeps 2.15 GB less.
- *What could go wrong:* the archive folder is on the same disk, so until it is copied elsewhere a disk failure takes it.

**Q7. The comment cut of the search's files (S454): go on with one more reading, cut less, or leave the comments?**
Asked on 2026-12-17; the step stands still until you answer.
- *Why it is asked:* the step's own rule stops it for you when a clean reader finds more than one false or lost comment
  per 1000 old lines after the corrections. The first reader found 6 over 2375 lines, and the author then 7 more; the
  second, after the fixes, found 3 new ones and one the old text already had, over 2437: 1.23 per 1000, 1.64 with it.
- *What it means:* comment lines in the five files go from 2437 to 527 and no code changes, shown by stripping the
  comments. A false comment cannot change a move; it can mislead whoever edits that line later.
- *A, recommended:* the four are fixed and a third reader reads it all again; it lands at 1 per 1000 or less, and each
  later step of the refactor gets two readers from the start. About an hour of agents each time, no machine time.
- *B:* only history, measurements and ids go, and the remaining sentences stay whole: safer, two to three times as many
  comment lines as A (an estimate).
- *C:* these comments stay as they are and only the dead code goes: nothing to risk, and not the cut you asked for.

### Later, each when its moment comes

Not asked now: each is put to you, whole, when its trigger arrives.
- **L1, at the start of phase two:** the trainer for the network and its dependency: a Python trainer on PyTorch and
  CUDA (recommended so far) or one written here in C++ for the CPU [DEC-384 (5), DEC-377 (6)].
- **L2, with L1:** how many nodes the engine searches per position when it generates the network's training data
  [C6n, DEC-377 (6)].
- **L3, at the release gauntlet's pre-registration (S389):** money or hardware for measurement, S347's options B and
  C, rented cores or a dedicated server. S347 priced a phase-two verdict at $66 to $86 on demand.
- **L4, after the next boundary that plays both drift points:** whether the drift readings keep both reference
  engines; you chose to keep both and look again later [DEC-424].
- **L5, with S431 in phase three:** the hand-written bishop-and-knight term, written to go with S129, which DEC-417
  retired for the engine's own endgame tables; S431 says the term is retired only by a decision of its own.
- **L6, when the first network ships:** in which phase S127 runs, the last tuning pass over the search's parameters.
- **L7, at the refactor's checkpoint (S446):** its result and a bench reading; S447 and S448 start on your word. The
  coordinator's choice that test- and tool-only code lives under `tools/support/` is yours to overturn there.
- **L8, asked on 2026-12-17:** the diff of `AGENTS.md` and `CLAUDE.md`, now Q5.
- **L9, at S388's start:** the full mutation pass is priced twice, in S450 and in S388; one pass instead of two saves
  12.9 / 14.9 / 17.7 machine-hours.
- **L10, with the release's licence check (S385's item (6), the provenance re-run at the release commit S392 names,
  before the cut):** whether the terms of the perft fixtures' sources are enough to ship them. The three files under
  `tests/assets/perft_json/` hold positions and node counts from the Chess Programming Wiki, which is CC BY-SA 3.0,
  and from a TalkChess forum post of 2013, which states no licence. S412 wrote down where each comes from and what
  each source says of its terms, and judged none: that judgement was left to you [S412's excludes, S385 F6].
  Stockfish re-derived 56 of the 63 counts at depth 1 or deeper in two of the files [S412]. The choices include
  keeping the files as they are, re-deriving every count by a tool so that no number rests on a source, or dropping
  a file.
- **L11, at the cut (S392):** the decision that closes phase one at `v1.0.0`, drafted for you with the evidence for
  each of DEC-384 (1)'s three conditions, and recorded only with your word [S392's accept (4)].

### For you to do, no answer needed

- **T1, push:** the commits since your last push wait for you.
- **T2, a day session on the MacBook** for S403's items (13), (14) and (15), the last S458's first reading, after the push.
- **T3, on the MacBook:** an old stash, `WIP on achesso: 80ad32a`, not this project's sessions', to keep or drop; its
  `.moltke.local.md` has no archive path (yours to write) and no measured throughput (its first match gives one);
  keep `commit.cleanup` unset there, as it was read on 2026-12-10, because the verdict block needs its `#` lines;
  after the pull, the doctest submodule's URL check `DEV_MANUAL.md` describes (S413).
- **T4, `README.md`**, yours, clones the project by an SSH URL that a reader without a GitHub key cannot use.
- **T5, the I/O pressure of 2026-12-07 to 2026-12-09** had no cause found; you suspected a package upgrade. Only if it
  comes back: `dmesg` is where to look.

### The coordinator's decisions, yours to reverse

DEC-422, DEC-423 and DEC-442 to DEC-448 were taken by the coordinator under your delegation
since your last ratification; each stands unless you reverse it. That ratification, DEC-419, covered DEC-398 to
DEC-404 only. Earlier rulings of the coordinator that were shown to you and never ratified, DEC-364 to DEC-368 among
them, stay yours to reverse too. With no decision, the coordinator also corrected `DEV_MANUAL.md`'s advice to check
a shell with `trap -p INT HUP`, which holds on bash 5.2 only (bash 3.2 prints nothing for a signal ignored at entry,
S403's reading); that correction is yours to reverse too. So is S428's keeping of one line of the comment study, a
third party's report of text an agent injects, read through a logging proxy and not labelled as leaked, which DEC-411
(5) does not name.

DEC-446 rules three points that were open to you. `test_ledger`, 54.7 to 54.9 s of its 60 s on the MacBook on
battery, is split into parts (S458), as you chose for `test_fastchess_script`, if the MacBook still reads it above
nine tenths of its limit once S420 has stopped the test's commits from being signed; otherwise S458 closes on that
reading. S415's aim that a part end within half its limit is not a rule; the bar for any test or part is nine tenths
of its limit, and one read above it is split. The first part of S124's bisection is not replayed for its speed dip
(DEC-363), since S124 has closed and the evaluation has changed twice since, so a replay would measure an engine
that no longer exists. DEC-440 to DEC-445 are written in the long form your short form of DEC-409 (4) had replaced;
they stay as committed, because entries are never rewritten, and every entry from DEC-446 on is short.

## Machine notes in force

- **Weekly `gate_extra` (the Watching line):** the last full run, `GATE-EXTRA-DONE 6 stages 3085 s`, 2026-12-17, on
  `b6db09e4`, over part II's `src/` fillers. The next is due by 2026-12-24 and
  has seven stages: S409 added `portable`, 538 s alone.
- **Kept on disk for S457:** the density stage's outputs (DEC-444 (5)); `adocs/data/S358_hold.tsv`'s `s126` row
  holds S126's run folder whole while S457 is open, and S439 removes nothing of it.
- **Short shas:** `git rev-parse --short` prints eight hex digits here since 2026-12-10; the boundary scripts spell
  seven (DEC-422) until S451 settles it.
- **Formatting:** both machines run clang-format 22 with `CLANG_FORMAT_MAJOR=22` (DEC-146, DEC-440 (5)); see Q4.
- **Briefs** that put `TMPDIR` under `.tuning/` export `GIT_CEILING_DIRECTORIES` beside it (the coordinator's ruling
  at S416's close).
- **A detached gate** is stopped by TERM to its process group (DEC-404).
- **Blunder's binary spins on a closed stdin:** never pipe a closed stdin into it (read on 2026-12-01; Blunder
  plays as a rating anchor, S380).

## Parked (human memory, carried forward; pruned on 2026-12-16 by S432)

Pruned: the items a decision or a done step closed, and cut to one line those a decision or a done step already
holds, each named in S432's step file; their full text is in `git show a68d02b9:adocs/status.md`.

- Parked:
  - **A full mutation pass over `tools/mutants/` on the current tree, a night
    job (2026-09-22):** S188's 34-mutant pass found S097's E21 unpinned by the
    deeper tree -- its mined row stopped separating the guard-dropped build
    -- and the pass covered only the X and E prefixes, so every other mined
    row and every older guard is unproved on a tree that has moved three
    times since it was killed. 128 mutants at about 240 s each is 8.5 h;
    schedule it for a night the machine has no run, or fold it into
    `tools/gate_extra.sh`'s weekly run as an eighth stage if the tool learns to
    run in the background of nothing. The two mined-row mutants outside S188's
    pass (S095's J row, S230's R01) are re-proved targeted before S188 lands.
  - **The enrichment pass continues as filler**, one file at a time as a step nears the top of the Open list,
    agent-only, owning no run (DEC-184 (7)).
  - **DEC-033's ordering conclusion is superseded by DEC-081; its measurement is not** (160 moves at sixteen
    times the search, 24.1 % of the error removed, 95 unchanged; DEC-033). S019 is still retired.
  - **S013's LMR SPRT was never formally concluded:** killed at 96 % LLR, +129.2 +/- 33.8 over 183 games
    (S013's step file). Do not read "passed" into it.
  - **Measurement capacity is still the binding constraint:** S105's regime and its x1.67 are in
    `plan_done/S105_sprt_harness_regime.md`; the book question is closed (DEC-182, DEC-189, DEC-190); S347
    priced the options, DEC-377 (4) queues runs for the night, and money or hardware is L3 above.
  - **The bounds decide whether a night buys a verdict at all:** a rule, DEC-063 (S068's two runs).
  - **Steps S001 to S016 were retro-stamped at moltke adoption** (DEC-001, DEC-027): their `done:` stamps are
    provenance, not evidence that any completion gate ran.
  - **NNUE: S029 stays parked in `plan_todo/`, whole, its id kept.** The network is phase two, after phase one is
    closed and versioned (DEC-384, which replaced DEC-179's un-parking at the mark; DEC-378).
