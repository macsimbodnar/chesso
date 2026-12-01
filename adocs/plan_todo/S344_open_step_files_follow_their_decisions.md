id:         S344
goal:       every open step file says what the decisions since it was written made of it, so an implementer briefed from the file builds to the plan in force
accepts:    (1) a dated amendment section in each of S267 (DEC-360, DEC-366: its place, the gauntlet and the 32+0.32 reading beside the drift point, what completes it), S126 and S133 (DEC-349 (5) and (6): the corpus and the held-out set they read; DEC-367: S126's place and research pass), S266 (its phase 1 was built on a tree that does not exist; `paused_by:` or a move back to `plan_todo/`, whichever the plan directories' rule requires, and DEC-367's condition), S102 (its screen waits on DEC-366 and DEC-367) and S152 (what DEC-366's reading leaves it); no accepts line is rewritten in place, the amendment states what replaces what; (2) S025 and S265 either carry an Open entry or `plan.md`'s rule "every pending step file appears as an Open entry" states their exemption as reserve files; (3) `plan_current/` holds only steps that are in progress or paused with `paused_by:` set; (4) `test_plan_citations`, `test_plan_touches` and `tools/plan_prose_check.py` green
touches:    adocs/plan_todo/, adocs/plan_current/, adocs/plan.md
excludes:   any change to what a step measures or accepts beyond what a recorded decision already made; anything under `adocs/plan_done/`
decisions:  DEC-349, DEC-360, DEC-366, DEC-367, DEC-259, DEC-171
closes:     2026-12-01_plan_adversarial-F11
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_plan_adversarial-F11`: S267's accepts place it "after S133 and before S126" and exclude "any rating
run"; S126 and S133 name the corpus DEC-349 retired; S266 sits in `plan_current/` built on a tree that was never
landed, with no `paused_by:`; S025 and S265 are pending files in no Open entry. An implementer is briefed from the
step file (AGENTS), so a stale file is a wrong brief. Filler under DEC-171: documents only.

## Shape

One Opus subagent, agent-only, documents only. The coordinator has already put a dated pointer to DEC-366 in S267
and to DEC-367 in S126, so the two steps that start first are not briefed stale; this step does the amendments in
full.
