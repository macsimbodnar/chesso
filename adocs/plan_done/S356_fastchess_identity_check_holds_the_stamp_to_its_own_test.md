id:         S356
goal:       `fastchess.sh`'s identity check has the holes S349 closed in `rating.sh` closed too
accepts:    (1) `check_identity` refuses an empty stamp and one under 7 characters, where today its prefix test accepts both; (2) a side's `-dirty` is held to the stamp's own test, `git diff --quiet HEAD` as `cmake/build_info.cmake` writes it, in the tree that side was built from, either way, where today it keys on the `git add -A` reading, which counts untracked files the stamp does not; the working-tree mode's `candidate.diff` keeps its form (DEC-254); (3) a reference from before S212, which answers the bare `Chesso`, still plays with the run saying the check did not happen, as `specs.md` describes; (4) each refusal is a case in the script's own test, red first; (5) the fastchess command line is unchanged, shown by a diff on one committed pair and one working-tree pair, so DEC-143 owes no A/A; `DEV_MANUAL.md` follows; both gated builds green
touches:    fastchess.sh, tests/, DEV_MANUAL.md
excludes:   how a reference is built or cached; `rating.sh`, done by S349
decisions:  DEC-020, DEC-254, DEC-171, DEC-143
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `9315cc20` in `chesso-s361`
done:       2026-12-17 -- on `9315cc20` (S377's tree): (1) a stamp under 7 characters, empty included, is refused on either side, case 42; (2) `-dirty` is held to `git diff --quiet HEAD` in the tree each side was built from, either way, case 43, and `candidate.diff` keeps its form; (3) the bare `Chesso` still plays with its line, case 24 unchanged; (4) cases 42 and 43 red first on `9315cc20`'s script, 7 `FAIL` lines and nothing else, then all 43 cases green, four mutants each killed by a named case; (5) the `fastchess` argv byte-identical before and after in five launch shapes, a working-tree pair and a committed pair among them, so DEC-143 owes no A/A; `DEV_MANUAL.md` rewritten where it allowed `-dirty` without requiring it, `MANUAL.md` checked, no change; the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, no bench; no step filed

## Why

Found by S349's implementer and its fast check, 2026-12-01: the two definitions of a dirty tree that S349 separated
in `rating.sh` are still one in `fastchess.sh`, and its prefix test accepts an empty or one-character stamp. No
build produces such a stamp today, and every recorded run's banner was read by hand, so this is filler under
DEC-171; it is the same class as DEC-020 and is closed before the next harness change rather than after.

## Work

2026-12-17, 12:52 to 13:10, on `9315cc20` in `chesso-s361`. Text and stub runs only: no build, no ctest, no engine.
Each script test run by hand at `nice -n 10`, one at a time, after a check that no `test_s380_stage.py` ran.

**The change.** `fastchess.sh` `check_identity` takes the tree a side was built from in place of an allow-dirty flag:
the checkout for a working-tree candidate, `.ref-builds/<sha>` for a reference or a `CAND` candidate, read off the
binary's path before the snapshot. In order it:

- plays the bare `Chesso` of a build before S212 with its line, now matched whole, so `Chesso  native` is not one;
- refuses a stamp under 7 characters: "the <label> says 'id name <answer>', whose stamp '<s>' is under 7 characters,
  too short to name a commit; <redo>";
- refuses another commit's sha, as before;
- asks `git diff --quiet HEAD` in that tree. Exit 0 with `-dirty`: "the <label> says '<stamp>', but 'git diff HEAD' in
  <tree>, the test its stamp is made by, finds nothing uncommitted, so it was built from edits no longer on disk;
  <redo>". Exit 1 without it: "... finds uncommitted changes it was built without; <redo>, or revert them". Any other
  exit: "git diff --quiet HEAD exited <n> in <tree>, so whether the <label>'s stamp should read -dirty is unknown".

`<redo>` names the fix for that side: "rebuild it with 'cmake --build build' and run again" for the working tree,
"clear it with 'git worktree remove --force <tree>' and run again, which rebuilds it" for a `.ref-builds/` one. The
`git add -A` reading keeps naming the candidate and saving `candidate.diff`, as DEC-254 has it. Size: `fastchess.sh`
+37 -30, all in the identity block and its comment.

**What it costs.** A tracked edit after the build, a document included, now needs a rebuild before the run, where it
was allowed. The rebuild recompiles the stamp's header and links, ten seconds, and the message says so. An
untracked note needs none. A reference worktree is clean by `ref_cache_ok` before it is played, so its side reads
as before.

**Tests.** `tests/test_fastchess_script.sh` gains cases 42 and 43 in the `sides` part, a shared refusal helper, and a
`last_case` variable for the split's guard. Cases 3 and 27 edit a tracked file and play the tree, so each plants its
working-tree stub again as `<HEAD>-dirty`, as the rebuild would stamp it; their assertions are unchanged, and both pass
on the old script too. Red on `9315cc20`'s script: 7 `FAIL` lines, all in cases 42 and 43, the controls and
preconditions green. Green: the four parts and `all`, 43 properties. `tests/test_audit_fastchess_candidate.sh` reads
as before, cases 1, 2 and 4 red, which are S361's.

**Mutants**, each killed: M1 the length check dropped (case 42, five `FAIL`); M2 the stamp test replaced by the
`git add -A` reading (case 43 and cases 27, 29); M3 the clean-beside-edits refusal dropped (case 43); M4 the
dirty-beside-nothing refusal dropped (case 43).

**The command line.** One sandbox per launch shape, fixed commit dates, the old and the new script each run in it with
`SRAND` fixed and a stub `fastchess` writing its argv; the snapshot name, the run stamp and the sandbox path masked:
a working tree with a `src/` change built `-dirty`; a committed pair, `CAND=HEAD~1 REF=HEAD` beside a dirty tree;
`AA=1 ROUNDS=100` on a clean tree; a reference answering the bare `Chesso`; and S426's shape, a staged `src/` change
and a staged document, `REF` the parent, `--nonreg`. All five identical, 39 to 45 arguments each.

**Left.** An untracked source under `src/` reaches the binary and not the stamp's test, so a clean stamp beside one
plays, as it should, and the name `cand-<HEAD>+<hex>` records it; nothing can tell such a binary from one built
before the file was added. A reference worktree dirtied by an outside hand after `ref_cache_ok` and before the probe
is now refused, where it was played if its stamp was clean.
