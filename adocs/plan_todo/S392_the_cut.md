id:         S392
goal:       phase one is closed: the release commit carries the local annotated tag `v1.0.0` for the owner to push, its evidence is in the owner's archive under DEC-235, a decision records the transition (DEC-014, DEC-384), and `plan.md`, `status.md` and `specs.md` say so
accepts:    (1) preconditions, each shown by a command in the stamp: every part-II entry of `plan.md`'s Open list and every part-III entry before this one is in `adocs/plan_done/`; S385's script re-run at the release commit exits 0 and every finding it made is closed or decided; `git diff --quiet <S388's commit> <release commit> -- src cmake CMakeLists.txt`; S366's binaries' bench and `id name` agree with the commit (its accept (1)); on an H1 of S126, S389 read and recorded; S390's notes at the top of `MANUAL.md` and S391's record committed; the TESTS gate green at the release commit; (2) `git tag -a v1.0.0` on the release commit, its message naming the engine commit, the bench and the notes' section, and `git show v1.0.0` printing it; local only, never pushed (GIT: the owner pushes); (3) the archive: S389's run on an H1, S388's logs and mutation table, S366's binaries with their sha256, each run set a `tar.xz` with a `.sha256` sidecar built under `.tuning/`, `xz -t` and `sha256sum -c` passed there, moved into the owner's folder and checked again from inside it (DEC-235, `.moltke.local.md`'s rule against writing in place); the corpora a phase-one record names listed with their sizes and archive state and not moved (DEC-372 (4)); (4) the transition decision, drafted for the owner and recorded with his word: phase one closed at `v1.0.0` on DEC-384 (1)'s three conditions, each with its evidence (DEC-389; this list's parts II and III closed and part IV carried by name in DEC-394; the tag); what phase two's first question is (the trainer and its dependency, DEC-384 (5)); (5) `plan.md`'s header and Open list, `specs.md`'s current state and `status.md` brought to the closed phase in the same commit; (6) the phase's finished worktrees and run directories cleaned up after finished work, as the owner's rule stands (DEC-392 (6)), by DEC-386 (6)'s procedure, each removal checked and listed; `chesso-s102p1` and `chesso-s102p1b` are kept with their trees whole, their build directories already removed on the owner's ruling (DEC-392 (6)), and the refused candidates' binaries under `/home/max/ws/engines/` stay; (7) `git diff --quiet <S388's commit> v1.0.0 -- src cmake CMakeLists.txt` exits 0, the check S390's notes point to
touches:    adocs/plan.md, adocs/status.md, adocs/specs.md, adocs/decisions.md, adocs/data/, adocs/plan_todo/S392_the_cut.md
excludes:   pushing the tag or any branch; starting anything of phase two (DEC-378, DEC-384 (2)); deleting a run directory or a worktree outside DEC-386 (6)'s procedure; `README.md`
decisions:  DEC-014, DEC-235, DEC-372, DEC-378, DEC-384, DEC-386, DEC-389, DEC-392, DEC-394
closes:
paused_by:
author:
done:

## Why

DEC-014: the transition between phases is a decision recorded when it happens, not a drift. DEC-384 (1): phase one
ends when the rating is certain, the open points are closed or carried by name with the code cleaned up, and the
engine is versioned. DEC-392 (4): 1.0.0, a local annotated tag the agent creates and the owner pushes.

## Order and price

Last. Agent work and the archive's compression in a compile window (minutes for logs; S375's archive of 66884100
bytes was built and verified inside its closing session).
