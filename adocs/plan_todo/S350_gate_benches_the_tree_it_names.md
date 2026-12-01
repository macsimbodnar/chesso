id:         S350
goal:       `tools/gate.sh` never compares a commit's `Bench:` line with a binary built from another tree, and never trusts a cached parent binary it has not identified
accepts:    (1) `tools/gate.sh <ref>` benches a build of `<ref>`, or refuses, where at `d10092f` it benches the working tree against `<ref>`'s message; the wrong comparison is reproduced first, on a planted commit whose message disagrees with the working tree's bench; (2) `--build-parent` identifies a cached `.ref-builds/` binary by `id name` before reusing it and rebuilds or refuses on a mismatch, seen first on a planted stale cache; (3) each case is in the gate's own test, red first; (4) the automatic gate's ordinary path, `--message` on the staged tree, is byte-identical in what it builds and prints, shown on one real commit; (5) `DEV_MANUAL.md`'s gate section follows; both gated builds green
touches:    tools/gate.sh, tests/, DEV_MANUAL.md
excludes:   `tools/gate_extra.sh`; what the gate checks beyond the bench signature
decisions:  DEC-140, DEC-171, DEC-220
closes:     2026-12-01_adversarial-F04
blocks:
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-01_adversarial.md`, F04, from the script's text, not run. The gate is what makes "every commit is green" and the `Bench:`
trailer mean something; two of its side paths compare a message with the wrong binary. `2026-09-10_adversarial-F06`'s
closure was partial. Filler under DEC-171: the ordinary path is not affected.

## Noted 2026-12-01, from S362's fast check

In ref mode the gate also reads the DEC-220 block's log from the working tree and the index (`[[ -f "$log_path" ]]`,
the `grep` and `sed` reads, `ls-files`), not from the ref's tree: `tools/gate.sh <old ref>` gives a false red after a
log is later edited, moved or trimmed, and ref mode on HEAD judges an unstaged edit of the log. Nothing is misjudged
today (all 47 logs are byte-identical at HEAD and at their own commits). The fix belongs with this step's: read the
log with `git show "$ref:$log_path"` in ref mode, beside the bench of the tree the ref names. No `accepts:` line is
rewritten; this is the same defect's second face.
