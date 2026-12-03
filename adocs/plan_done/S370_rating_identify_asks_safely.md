id:         S370
goal:       `rating.sh`'s `identify()`, and S152's `ask_id` and its `options.txt` capture, send `quit` only after the engine has answered `uci`, so an engine that exits on a `quit` already in its input is identified instead of refused
accepts:    (1) `tests/test_rating_script.sh` gains a stub engine that, as Asymptote 0.8 and Daydreamer 2.0.0-pre2 did on 2026-12-02, exits without answering when `quit` is in its input together with `uci`, and answers in full when `quit` comes later: seen red first on today's `identify()` (the run refuses with "printed no 'id name' line within 5s of 'uci'"), green after; the stubs that answer at once still pass, and a stub that never exits on `quit` (Blunder 8.5.5's habit) is still identified inside the 5-s bound; (2) `adocs/data/S152_reading.sh` asks the same way in `ask_id` and in the `options.txt` capture, and `check probe` on that stub identifies it (by hand, recorded in the stamp: the script has no suite test); (3) the `fastchess` command line `rating.sh` issues is byte-identical before and after, shown by a diff in the test's sandbox, and the step states what DEC-143's words give for a change to the identity check alone (below) and stops for the coordinator's ruling on the A/A; (4) `references.tsv`'s header sentence on what `identify()` sends and `DEV_MANUAL.md`'s "Every engine is asked `uci`" paragraph say what it sends now; both gated builds green
touches:    rating.sh, tests/test_rating_script.sh, adocs/data/S152_reading.sh, references.tsv (its header only), DEV_MANUAL.md
excludes:   anything about how games are played -- pairings, control, Hash, adjudication, book, concurrency; `fastchess.sh`'s identity check and `tools/spsa_driver.py`'s, which ask only chesso builds, and chesso answers `uci` before it reads the `quit` behind it; the anchor set and S152's admission of anchors, which DEC-383 closed with the slot below the mark empty; starting before S152's last run has ended
decisions:  DEC-143, DEC-171, DEC-369, DEC-382, DEC-383
closes:     <!-- none: found by S152's install, 2026-12-02, not by an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185), 2026-12-02
done:       2026-12-03 -- accepts (1)-(4) hold. (1) tests/test_rating_script.sh cases 19-21: red seen on 0178dd8's rating.sh, case 19 alone (2 failures, "engine_delta printed no 'id name' line within 5s of 'uci'"), green after; case 20 (never exits on quit) green before and after. (2) S152_reading.sh's uci_answer/ask_id ask the same way; check probe on case 19's stub printed "probing delta" with its options.txt and identified both bridges; at 42378ca it refused at the list step, the day's page not cached and nothing allowed to leave the machine (curl stand-in); at 8c3cd75, 09:07, the page cached, it ran through to S152-CHECK-OK (.tuning/coord/S152/check_probe_delta_20261203_090748/), and the same function then asked S375's ten candidates in their own check probe, ten of ten S152-CHECK-OK. (3) case 21: fastchess argv identical to 0178dd8's, 43 arguments, bracket and rated, and a one-token mutant reference fails it; the coordinator ruled on that evidence that DEC-143 owes no A/A; the real engine (chesso-0178dd8-native) answers "Chesso 0178dd8 native" through the old and the new form, its whole uci answer byte-identical. (4) references.tsv header and DEV_MANUAL.md updated; MANUAL.md checked, no change. Design: quit only after uciok, the end of the engine or 100 polls of 0.05 s, under timeout -k 1 5; the test's time 3.7 s -> about 12.5 s, a real run about a second. Fast check: no defect; its gap, the anchors never asked through the new function, closed after the commit -- all nine identified through identify() and ask_id; two trivial notes kept: a full disk is blamed on the engine, and an engine that never prints uciok is ended by TERM at the limit. Asymptote 0.8 and Daydreamer 2.0.0-pre2, empty through the old form, are identified through the new. Gate: tools/gate.sh green, fast suite 69/69 in both builds; no src/ change, no Bench.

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

## Written 2026-12-02, 21:46 to 22:01 CET, while S152's gauntlet held the machine

The coordinator's brief started the writing before S152's last run ended, against `excludes:`: nothing was run that
touches the machine or the run, nothing of the engines' and nothing of the suite, and nothing is committed.

**What was written.**

- `rating.sh` `identify`: `uci` is sent alone. The engine runs under `$timeout_cmd -k 1 5`, its stdout into `answer`
  in a `mktemp -d` scratch directory under `${TMPDIR:-/tmp}`, named `chesso-identify.*` and not `chesso-rated.*`,
  the pattern S152's banner stage lists; that side of the pipe writes `ended` when the limit returns. The writer polls
  every 0.05 s and sends `quit` once `uciok` is in the answer, `ended` exists, or 100 polls have passed, a backstop the
  limit reaches first. The name is read from the file and the directory removed before the function returns. Status
  2 when no scratch directory can be made, and both callers refuse by that name, so the engine is not blamed.
- The choice the Why left open, with its cost: read until `uciok`, no fixed pause. A quick engine costs one poll, 0.07
  s wall measured below; a pause costs its whole length per engine, ten a run, and still loses to an engine slower
  than the pause.
- `adocs/data/S152_reading.sh` `uci_answer`: the same body, with `timeout` (the script is Linux-only), printing the
  whole answer CR-stripped; `ask_id` reads `id name` from it, and the `options.txt` capture is `uci_answer` into the
  file. Its four callers refuse by name on status 2.
- `tests/test_rating_script.sh`: case 19, the stub `delta` -- reads `uci`, and if a line is waiting within a second
  (`read -t 1`, whole because macOS's bash 3.2 takes no fraction) and it is `quit`, exits unanswered; otherwise
  answers in full and reads until `quit` or end of input -- with the precondition that it prints nothing to `uci` and
  `quit` in one write, then a run that must reach the banner with `delta` an opponent and `name=delta` in fastchess's
  argv, and no scratch directory left. Case 20, the stub `echo` (answers, then `exec sleep 30`) under a gtimeout stub
  that enforces the limit in 1 s as case 18's does and records each probe's limit, engine and exit status: five
  probes, each `-k 1 5`, `echo`'s ended by the limit (143), the run at the banner. Case 21, run only when a reference
  `rating.sh` is the third argument: both scripts in the sandbox, `--bracket` and rated, fastchess's argv diffed
  after masking the snapshot's mktemp name, the one argument two runs of one script differ in; identical prints the
  argument count and `cksum`.
- `references.tsv`'s header, the paragraph on what Nawito, Puffin and FabChess answered; `DEV_MANUAL.md`, a paragraph
  after "Every engine is asked `uci`". `MANUAL.md` checked: it documents chesso's UCI surface, says nothing of what
  `rating.sh` sends, no change. `adocs/specs.md` read: its identity paragraph names what `rating.sh` refuses, not what
  it sends; no change proposed.
- Not touched: the banner lines and the trimmer comment another change edits (this diff's hunks sit at 0178dd8's lines
  163 to 189 and 273 only), and the fastchess invocation, whose text from `fastchess \` to its last `tee` is
  byte-identical to 0178dd8's (a `diff` of the two, run tonight).

**What was run tonight.** `bash -n` on the three scripts: all parse. The narrow experiment: `identify()` copied alone
by its line range into a scratch script under `set -euo pipefail`, the limit through a shim that runs the real GNU
`timeout`, records the `-k 1 5` asked and replaces the 5 by 3 s for the quick and late stubs and 1 s for the two
that never end, so no run took over 1.1 s. Stubs in the session's scratchpad, none named `fastchess` or `chesso`:

| stub | habit | name returned | wall | user+sys | stub alive after |
|---|---|---|---|---|---|
| `alpha` | answers at once, exits unread | alpha | 0.068 s | 0.019 s | no |
| `delta` | case 19's | delta | 1.072 s | 0.066 s | no |
| `silent` | `exit 0` | (empty) | 0.070 s | 0.020 s | no |
| `echo` | answers, never exits | echo | 1.027 s | 0.020 s | no |
| `never` | `exec sleep 30` | (empty) | 1.061 s | 0.066 s | no |

`delta` alone, sent `uci` and `quit` in one write, printed nothing (the precondition). Every probe asked `-k 1 5`
and no `chesso-identify.*` was left. `adocs/data/S152_reading.sh`'s `uci_answer` and `ask_id`, copied alone the same
way with the shim first on PATH as `timeout`: `alpha` 0.145 s, `delta` 2.121 s, `echo` 2.036 s wall, each asked twice
(`ask_id`, then the `options.txt` capture), each options file `id name <stub>` then `uciok`, no `s152-uci.*` left.

**What remains, in order, after the match has ended.**

1. The worktree brought to the main tree's HEAD, the banner change landed first (the coordinator's; no stash).
2. The red, the new test against the unchanged script: `mkdir -p .tuning/s370_old/tools && git show <parent>:rating.sh
   > .tuning/s370_old/rating.sh && cp tools/trim_console.py .tuning/s370_old/tools/ && bash tests/test_rating_script.sh
   .tuning/s370_old/rating.sh build_release.sh` -- expected: case 19's two failures, its marker naming `engine_delta
   printed no 'id name' line within 5s of 'uci'`, every other case green. Once seen, the test header's S370 note
   says it was red, which tonight it does not claim.
3. The green: `bash tests/test_rating_script.sh rating.sh build_release.sh`, `ok`.
4. Accept (3): the same with `.tuning/s370_old/rating.sh` as the third argument, and again with 0178dd8's; the two
   `21 (...)` lines, counts and `cksum`, go into the stamp. The sandbox's candidate is a stub, so beside it: the new
   `identify()`, copied alone as tonight, on `build/src/chesso` answers the same `id name` as `printf 'uci\nquit\n'`
   piped into it -- the reading below rests on that.
5. Both gated builds, the TESTS chain.
6. Accept (2), `check probe` by hand on case 19's stub, written outside `/home/max/ws/engines/`. Only from a
   committed tree: the stage refuses "the harness differs from HEAD" while `rating.sh` or `references.tsv` differ, so
   it runs after the code commit, in the tree that holds it. It also wants the pinned kernel, fastchess and 12 cores,
   asks the bridges Leorik 2.4 and Weiss 1.1, and fetches the day's list by curl unless
   `.tuning/coord/S152/list/` there holds it; the stub's list name must be on that list to reach `S152-CHECK-OK`.
   Proposed: `adocs/data/S152_reading.sh check probe delta <stub> "Asymptote 0.8"`, the engine the stub imitates;
   nothing is played. Read: `preflight.txt`'s `probing     delta` line, and `options.txt` holding `uciok`.
7. The fast check, the stamp, `plan.md` and `status.md`, the commit: the coordinator's.

**DEC-143, what its words give.** "A fixed-rounds A/A of 1000 games is taken after every change to the harness --
fastchess version, book, adjudication, machine." This change is none of the four. From the code: `identify()` runs in
the manifest walk and on the snapshot, both before fastchess starts; every process it starts has ended when it
returns, because it waits for both sides of its pipe and the limit ends the engine; and its answer reaches fastchess
only as a gate. The opponents are passed under the manifest's `uci_name`, not under what they answered, and the
candidate under `chesso-<stamp>` from chesso's answer, which is the same string before and after because chesso
answers `uci` before it reads the `quit` behind it (this file's `excludes:`; checked in item 4 above). Read with S349's precedent, the words owe no A/A if case 21 shows
the argument vector identical in both modes. Stopped here: the coordinator rules.

**Where the code departs from this file's text.** (a) The `|| true` stays, but the 124 no longer reaches it: the
engine's side of the pipe ends on writing `ended`. What it holds now is the writer's SIGPIPE, 141, from an engine that
answers and exits unread; its comment says both. (b) "Inside the 5-s bound": the limit is `-k 1 5` as before, `TERM`
at 5 s and `KILL` a second later; the test enforces it in 1 s, as case 18 does. (c) `excludes:` says not before
S152's last run ends; the writing began during it, by the brief, and nothing lands before it ends.

## Results, 2026-12-03, 07:00 to 07:06 CET, the machine free after S152's second control

Before any run the worktree was returned to S370 alone, S371's work set aside under `.tuning/coord/S371/`: `git diff
--quiet` clean, nothing untracked, and `git diff --cached --binary 0178dd8` byte-identical to the exported diff of
2026-12-02 (sha256 `1ace1d75...`). So each run below tested S370 and nothing else. Load 0.19 at the first run.

**The red**, the new test against 0178dd8's `rating.sh` (`git show 0178dd8:rating.sh`, its own `tools/trim_console.py`
beside it), exit 1, 3.69 s wall:

```
FAIL: 19: an engine that exits on a 'quit' already in its input was not identified
--- out.txt ---
    RATING-RUN-FAILED: /tmp/chesso-rating-smoke.l8k2OQ/engine_delta printed no 'id name' line within 5s of 'uci'
--- end ---
FAIL: 19: the engine identified late did not reach fastchess as 'name=delta'
--- out.txt ---
    RATING-RUN-FAILED: /tmp/chesso-rating-smoke.l8k2OQ/engine_delta printed no 'id name' line within 5s of 'uci'
--- end ---
2 failure(s)
```

Case 19 alone failed, its precondition holding (the stub silent to `uci` and `quit` in one write); cases 1 to 18 and
20 green there, 21 skipped without a third argument. The test header's S370 note now says it was red.

**The green**, against S370's `rating.sh`: `ok`, exit 0, 12.55 s wall (2.16 s user, 4.89 s sys). Cases 19 and 20 pass,
21 skipped without a third argument; re-run after the header note's rewording, `ok` again.

**Accept (3)**, the same with 0178dd8's `rating.sh` as the third argument (0178dd8 is also this worktree's HEAD, so
the parent and 0178dd8 are one run): exit 0,

```
21 (bracket): fastchess argv identical to the reference's, 43 arguments, cksum 2824110635 713
21 (rated): fastchess argv identical to the reference's, 43 arguments, cksum 1047428355 714
ok
```

The `cksum` moves from run to run, because the argv carries the sandbox's own mktemp path; the identity is within one
run, both scripts in one sandbox (a re-run read 1263408444 713 and 1161458930 714, identical again). A copy of the
test that keeps its sandbox, run the same way, gave `diff` and `cmp` of the two rated argv files no difference. The rated argv, sandbox path written `$tmp`, masked snapshot name as the test masks it:

```
-engine cmd=$tmp/out/chesso-rated.XXXXXX name=chesso-71e2ce9 -engine cmd=$tmp/engine_alpha name=alpha
-engine cmd=$tmp/engine_bravo name=bravo -engine cmd=$tmp/engine_charlie name=charlie -tournament gauntlet -seeds 1
-openings file=$tmp/books/8moves_v3.pgn format=pgn order=random -each tc=10+0.2 option.Hash=128 -draw movenumber=40
movecount=8 score=10 -resign movecount=3 score=400 twosided=true -rounds 334 -games 2 -repeat -concurrency 8 -recover
-pgnout file=$tmp/out/run/games.pgn -log file=$tmp/out/run/fastchess.log
```

The case catches a difference: a reference whose only edit is `-seeds 1` -> `-seeds 2` failed it in both modes
(argument 16, `2` against `1`), exit 1.

**The real engine through both forms.** `/home/max/ws/chesso/build/chesso` does not exist, so by the coordinator's
rule `/home/max/ws/chesso/.tuning/coord/S375/engine/chesso-0178dd8-native` (sha256 `e2841017...`), run in place,
read-only, with the real `timeout -k 1 5`: the old form (`uci` and `quit` in one write), the new `identify()` copied
alone, and S152's new `ask_id` copied alone all answered `Chesso 0178dd8 native`, the new `identify()` in 0.06 s wall;
the whole answer through the old form and through `uci_answer` byte-identical (8 lines, 5 options); no scratch
directory left. That is what the DEC-143 reading above rests on for the candidate's `name=`.

**Checks needing no build.** `bash -n` on the three scripts; `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check`, exit
0 (no C++ in this diff); all 284 tracked python files parse (`ast`); `tools/plan_prose_check.py` `--citations`
(35 files, 0 flagged), `--touches` (0 flagged), `--params` and `--gate`, exit 0; `tests/test_s152_void_anchor.sh`,
which drives `adocs/data/S152_reading.sh read`, 0 failures. The two builds' suites were not run here: no build tree
in the worktree, and none is made at 99 % disk; the gate runs in the main tree when the coordinator lands the diff.

**A cost to read.** The test took 3.69 s on 0178dd8's script and 12.55 s on S370's. The test runs `rating.sh` about
two dozen times, each asking four or five engines, so the difference is near 0.1 s a probe; the likely cause, not
measured, is a first poll that lands before the stub has started, then one 0.05 s sleep and the scratch directory's
forks. The fast label's limit for the test is 60 s; on a machine where fork costs more, the margin shrinks. A real
run asks ten engines: about a second, the 0.06 s measured on chesso above being one probe.

**What remains.** The coordinator's gate in the main tree, both builds; then `check probe` by hand, accept (2), after
the code commit (the earlier section's item 6); the fast check; the stamp.

## Results after the commit, 2026-12-03, 08:03 to 08:05 CET (the implementer's, merged by the coordinator)

Written 2026-12-03 08:05 CET by S370's implementer. Run 08:03 to 08:05 CET in the main tree at HEAD 42378ca (on
f75e546), its harness files equal to HEAD; `identify()` in 42378ca's `rating.sh` byte-identical to the worktree's
that the red and green ran on. Nothing tracked was edited; no build, suite or match.

How the probes were run: a `timeout` stand-in first on PATH recorded each probe's PID and `exec`ed the real
`/usr/bin/timeout` with the arguments unchanged (`-k 1 5` every time), so each probe's process group could be checked
by its PID afterwards; scratch under the session's scratchpad (`TMPDIR` there). After every block, no process was
left in any recorded PID's group, and no scratch directory was left.

**Accept (2), `check probe` on case 19's stub, by hand.** `adocs/data/S152_reading.sh check probe delta <stub>
"Asymptote 0.8"` from the main tree. The stub is case 19's with one `option name Hash` line added after `uciok`, so
the options capture has a line to show; it was silent to `uci` and `quit` in one write (checked first). Nothing may
leave the machine today and the day's list page was not cached (`ccrl_2026-12-03.html` absent; 12-02's present), so
a `curl` stand-in on PATH refused offline (exit 7). The stage asks the stub and the bridges before the list step, so
both ran unchanged; it then refused at the list, as written. Output (`.tuning/coord/S152/check_probe_delta_20261203_080349/`):

```
S152 probe, check, 2026-12-03 08:03:49 +0100
head        42378ca (2026-12-03 08:02:01 +0100)
machine     kernel 7.2.15-76070215-generic, 12 cores, governor powersave (read, not set), load 0.17
fastchess   fastchess alpha 1.8.1 20260720-daa3ea2; ordo 1.2.6
probing     delta (Asymptote 0.8)  .../s370post/stub_delta  md5 e6b920b94aa53997cfbad334596ae26b
            option name Hash type spin default 16 min 1 max 1024
anchor      Leorik 2.4 (Leorik 2.4)  md5 8e53f8903322383a831e1e0a8a8630bc  answers its name
anchor      Weiss 1.1 (Weiss 1.1)  md5 a7868b74724741e357ae6c3ea23f3ecf  answers its name
curl stand-in: not fetched: -sSL --fail --max-time 120 -o .../.tuning/coord/S152/list/ccrl_2026-12-03.html.part https://computerchess.org.uk/ccrl/404/rating_list_all.html
S152-CHECK-FAILED: S152 probe: the list at https://computerchess.org.uk/ccrl/404/rating_list_all.html did not answer; nothing was played -- retry later
```

`ask_id` returned `delta` (the stage refuses any other answer before the `probing` line), and `options.txt` holds
`id name delta`, `uciok`, `option name Hash ...`. `S152-CHECK-OK` was not reached, for the list alone; no `.part`
file was left.

**The fast check's gap: the nine anchors through the committed functions.** `identify()` and `uci_answer`/`ask_id`
copied out of 42378ca into a script outside the repository, each of `references.tsv`'s nine rows (42378ca's) asked
once through each, under `set -euo pipefail`, 08:04:12 to 08:04:18:

| manifest name | binary | `identify()` | s | `ask_id` | s |
|---|---|---|---|---|---|
| Blunder 7.1.0 | blunder-7.1.0.bin | Blunder 7.1.0 | 0.07 | Blunder 7.1.0 | 0.10 |
| Leorik 2.1 | Leorik-2.1.bin | Leorik 2.1 | 0.22 | Leorik 2.1 | 0.22 |
| Blunder 8.5.5 | blunder-8.5.5.bin | Blunder 8.5.5 | 1.63 | Blunder 8.5.5 | 1.70 |
| Nawito-22.07 | nawito-22.07.bin | Nawito-22.07 | 0.09 | Nawito-22.07 | 0.10 |
| Leorik 2.4 | Leorik-2.4.bin | Leorik 2.4 | 0.29 | Leorik 2.4 | 0.28 |
| Puffin 5.0 | puffin-5.0.bin | Puffin 5.0 | 0.27 | Puffin 5.0 | 0.22 |
| Weiss 1.1 | weiss-1.1.bin | Weiss 1.1 | 0.07 | Weiss 1.1 | 0.10 |
| FabChess v1.16 BMI2 | fabchess-1.16.bin | FabChess v1.16 BMI2 | 0.19 | FabChess v1.16 BMI2 | 0.13 |
| Stash v30.0 | stash-30.0.bin | Stash v30.0 | 0.06 | Stash v30.0 | 0.06 |

Nine of nine equal to the manifest through both, no refusal; 18 probes, none left running. Blunder 8.5.5 ended
itself in about 1.6 s, under the 5-s limit, where `rating.sh`'s comment says it does not exit on `quit` (it may end on
end of input; not looked into, and nothing depends on it).

**The two engines that caused the step** (information only; neither is a candidate today), from
`/home/max/ws/engines/`:

| binary | old form, `uci` and `quit` in one write | `identify()` | `ask_id` |
|---|---|---|---|
| asymptote-0.8.bin | (empty) 0.01 s | Asymptote 0.8, 0.07 s | Asymptote 0.8, 0.09 s |
| daydreamer-2.0.0-pre2.bin | (empty) 0.09 s | Daydreamer 2.0.0-pre2 (2.0.0-pre2-dirty-97e5c32), 0.06 s | the same, 0.06 s |

The old form reproduces the defect on both; the new functions identify both.

**Accept (2), reached at 09:07 CET at `8c3cd75` (the coordinator).** The same command, the day's page then cached (`.tuning/coord/S152/list/ccrl_2026-12-03.html`, fetched once that morning by the stage's plain `curl`): the preflight shows the stub asked (`id name delta`, `uciok` in `options.txt`), both bridges answering their names, the list read and the stage at `command probe`; it ended `S152-CHECK-OK` (`.tuning/coord/S152/check_probe_delta_20261203_090748/`). S375's ten candidates were then each asked by the same function in their own `check probe` between 09:08 and 12:22, ten of ten `S152-CHECK-OK` (`.tuning/coord/S375/probe_chain.log`).
