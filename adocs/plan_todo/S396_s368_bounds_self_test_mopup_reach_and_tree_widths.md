id:         S396
goal:       `adocs/data/S368_bounds.py --self-test` kills a model whose mop-up reach forgets the negative side, exercises the tree's own reaches and widths again or fails when the fixture no longer matches them, and `plants` says why it refuses a tree past the form before S368
accepts:    (1) the survivor first, observed and not assumed: the mutant of `groups` that writes mop-up's reach as `high` where the script has `max(high, -low)` passes the self-test at this step's start, and the record holds the run; (2) a vector the self-test draws or plants puts pieces plus a negative mop-up above stage one, so that this mutant and its closed-form counterpart in `adocs/data/S126_refit.py` `mopup_terms` (`max(above, below)` cut to `above`) are each killed, both runs recorded; (3) the random vectors run at the tree's reaches and array widths again, or the self-test fails when the fixture's keys, widths or reaches differ from the tree vector's: the step chooses, says why, and shows the chosen guard red on a planted difference; (4) `plants --tree` on a tree whose constants the form before S368 already refuses names that cause in its refusal, or plants from the fixture: the step chooses and says why; (5) no existing assertion is relaxed, the eight plants' edges are unchanged against S368's record, and the self-test is green on HEAD and on a refit tree (S126's candidate, or its landed commit); (6) the TESTS gate in both builds
touches:    adocs/data/S368_bounds.py (`self_test`, `random_vector`, `plants_cmd`, and one plan beside `plant_plans`' eight only if accept (2) needs it), adocs/data/README.md
excludes:   the four closed forms and the static_asserts they mirror; `smallest`'s bisection; `plant_plans`' eight existing plans and their recorded edges; the fixture's vector, `adocs/data/S384_fixture_5c695bf.json`; any change to src/
closes:
paused_by:
author:
done:

## Why

Found at S384's close, 2026-12-05, by its implementer's mutation pass and by its fast check. Filler under DEC-171:
a gap in the self-test of a compile-time proof reaches no play and moves no reported score. Three things, all in
`adocs/data/S368_bounds.py`, none caused by S384.

**The survivor.** `groups` gives the model mop-up's reach as `max(high, -low)`. Cut to `high`, the self-test still
reads 0 failures, at S384's base and after it. The model's `enumerated` never exceeds stage one when mop-up is
negative: over `random_vector`'s 300 draws, 237 halves have `-low` above `high` and none of them puts pieces plus
mop-up above stage one, and `plant_plans`' `mopup_kings` only raises `mopup_mg` upward. The closed form's side of the
same reach is `mopup_terms` in `adocs/data/S126_refit.py` (`max(above, below)`), read through `with_mopup_of`. No
shipped or candidate vector has a negative mop-up weight, so nothing is wrong in the tree; the self-test would not
say so if something were.

**The random vectors left the tree.** S384 moved `random_vector`'s base from the tree's vector to the fixture, as
its accept (3) asked. `random_vector` redraws every value the four bounds read, so the base gives only the reaches
(`REACHES` in `adocs/data/S126_refit.py`) and the array widths. At HEAD and on S126's candidate these equal the
fixture's, and nothing is lost today. A later change under src/ to a reach or a width would be exercised by one
vector, the tree's, where it was exercised by 300; and nothing fails when the fixture, bound by `FIXTURE_SHA256` to
its bytes, stops matching what `vector_of` reads from the tree.

**`plants` on a refit tree.** `plants_cmd` reads the tree's vector and hands it to `plant_specs`, as `self_test`
did before S384: on S126's candidate it prints `refused: no edge in [43, 65536]` and writes nothing. The refusal is
right, since the eight headers cannot be planted on such a tree, and it does not say why.

**Unmeasured.** Whether accept (2) is met by a draw rule in `random_vector` or needs a ninth plan; whether accept
(3)'s guard on keys and widths can hold through a later change of the evaluation's arrays without the fixture being
re-derived at a commit whose constants the form before S368 refuses. The step reads both before it chooses.
