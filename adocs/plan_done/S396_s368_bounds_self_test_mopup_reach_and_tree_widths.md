id:         S396
goal:       `adocs/data/S368_bounds.py --self-test` kills a model whose mop-up reach forgets the negative side, exercises the tree's own reaches and widths again or fails when the fixture no longer matches them, and `plants` says why it refuses a tree past the form before S368
accepts:    (1) the survivor first, observed and not assumed: the mutant of `groups` that writes mop-up's reach as `high` where the script has `max(high, -low)` passes the self-test at this step's start, and the record holds the run; (2) a vector the self-test draws or plants puts pieces plus a negative mop-up above stage one, so that this mutant and its closed-form counterpart in `adocs/data/S126_refit.py` `mopup_terms` (`max(above, below)` cut to `above`) are each killed, both runs recorded; (3) the random vectors run at the tree's reaches and array widths again, or the self-test fails when the fixture's keys, widths or reaches differ from the tree vector's: the step chooses, says why, and shows the chosen guard red on a planted difference; (4) `plants --tree` on a tree whose constants the form before S368 already refuses names that cause in its refusal, or plants from the fixture: the step chooses and says why; (5) no existing assertion is relaxed, the eight plants' edges are unchanged against S368's record, and the self-test is green on HEAD and on a refit tree (S126's candidate, or its landed commit); (6) the TESTS gate in both builds
touches:    adocs/data/S368_bounds.py (`self_test`, `random_vector`, `plants_cmd`, and one plan beside `plant_plans`' eight only if accept (2) needs it), adocs/data/README.md
excludes:   the four closed forms and the static_asserts they mirror; `smallest`'s bisection; `plant_plans`' eight existing plans and their recorded edges; the fixture's vector, `adocs/data/S384_fixture_5c695bf.json`; any change to src/
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-05, briefed by the coordinator
done:       2026-12-05 -- the suite green in both builds at the closing commit (`tools/gate.sh`, the coordinator's); the survivor seen first on the unmodified script, `groups`' mop-up reach cut to `high` 0 failures, and its closed-form counterpart in `S126_refit.py` `mopup_terms` (`above` for `max(above, below)`) 0 failures; 100 pawn-free draws (seed 396, every pawn array zeroed by `random_vector(..., pawns=False)`) beside the 300 of seed 368, at least one required to put a negative mop-up beside the pieces above stage one (41 do), kill both, 41 failures each, and the rule's zeroing disabled is red on that requirement; no ninth plan; the random vectors drawn around the tree's own vector again, each checked to hold its names, widths and reaches, not a guard on the fixture, which no commit after S126 could re-derive: put back on the fixture they read 400 failures on a planted reach and on a planted width and 0 on HEAD, and a model capping an outpost's count at fifteen is red on the planted reach under this script and green under S384's; `plants` refuses a tree past the form before S368 by naming each bound (S126's candidate: `stage_one_bound 40759, stage_one_with_mopup 43123, over 32767`, nothing written, where it printed `no edge in [43, 65536]`), not by planting from the fixture, whose eight headers over the candidate's constants still give their named outcome but six of them not at their stated smallest value; its guard in the self-test, since the fast check on constants planted whatever the tree's (every array the four bounds read zero, a king's distance at 200, between the forms, and at 1000, past both), requires each bound the form before S368 refuses named at its value and only those: `plants_cmd` reading S368's form there and a refusal naming `stage_one_bound` alone, 0 failures under the first guard, read 2 each on HEAD's tree and on the candidate, the refusal disabled 2 (1 under the first guard); no assertion relaxed, the 300 draws reading as before on both trees; the eight edges equal S368's `plants.txt`, 8 of 8, and `plants` on HEAD writes `S368_plants/` byte for byte; the self-test green on HEAD (2.80 s; 2.61 s at the first pass, 1.87 s before the step) and on S126's candidate (`chesso-s126r`'s working `src/` in a scratch copy, 2.83 s); both gated builds 78/78 in the worktree at the first pass, none skipped, format silent, and after the fast check `test_s368_bounds` green in both, format silent; `plan_prose_check.py` in its five modes and `tests/test_plan_citations.py` green; `DEV_MANUAL.md` and `MANUAL.md` checked, neither changed; `adocs/data/README.md`'s two rows amended; `tests/CMakeLists.txt` unchanged (its comment's ~2 s is now 2.8 s); no `src/` change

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

## Work

Every command and its output is in the hand-back's `S396_checks.txt`; scratch trees were copies of a tree's `src/`
beside this worktree's `tools/` and `adocs/data/` readers, nothing written in another tree.

**The survivor, first (accept (1)).** On the unmodified script, HEAD's tree copied to scratch, `groups`' mop-up line
`out["mopup"] = ("mopup", max(high, -low))` cut to `("mopup", high)`: `self-test: 0 failures`, exit 0. Its closed-form
counterpart, `S126_refit.py` `mopup_terms` returning `above` where it returns `max(above, below)`: 0 failures, exit 0.
The unmodified self-test reads 0 failures in 1.87 s on HEAD and 0 on the refit tree.

**Unmeasured, read first.** (a) Over the 300 draws (seed 368), 237 halves have mop-up's smallest add negated above its
largest, and no half puts mop-up of either sign beside the pieces above stage one: fifteen men a side over fourteen
pawn arrays outweigh mop-up's 25 adds, so the random vectors never reached the part of `stage_one_with_mopup` beside
the pieces at all, and only `mopup_kings`, positive, did. A draw rule suffices: 100 draws of seed 396 with every pawn
array then zeroed put a negative mop-up above stage one on 41 of them. No ninth plan, which would also have changed what
`plants` writes and what `accept3` counts (it refuses a `plants.txt` that names other than eight). (b) The refit's
constants are past the form before S368 (`stage_one_bound` 40759, `stage_one_with_mopup` 43123, over 32767), and
`plant_specs` finds no edge on them; a fixture re-derived at any commit carrying them gives the plants no start, and
the stated command re-derives `5c695bf`'s widths and reaches only. A guard failing on a fixture-tree difference would
turn every later change of an array's width or a reach red with no way out but a vector built by hand. Both read
before choosing.

**Accept (2): a pawn-free draw rule.** `random_vector(base, rng, pawns=False)` zeroes every array `groups` counts as
`pawns` (`PAWN_ARRAYS`) after drawing, as on the boards mop-up adds on (`mopup_counts()` fires only with no pawn on the
board). `self_test` draws `PAWN_FREE_VECTORS`, 100, of them from their own `random.Random(396)`, so the 300 draws of
seed 368 draw the same values as before; each gets the checks the 300 get. `negative_mopup_sets` reads, from `groups`'
pieces and pawns and from mop-up's own adds (never from `groups`' reach of it), whether a negative mop-up beside the
pieces is above stage one and above the pieces beside its positive side; the self-test requires at least one such
vector, so a later change of the draw cannot lose the kill silently. Red: the `groups` mutant 41 failures, the
`mopup_terms` mutant 41 failures (exit 1, each `pawn-free vector i, stage_one_with_mopup: model ..., form ...`), the
41 vectors `negative_mopup_sets` counts; the rule's zeroing disabled (`if not pawns:` to `if False:`): 1 failure, `no
pawn-free vector puts a negative mop-up beside the pieces above stage one`. Green unmutated: 41 of 100.

**Accept (3): the random vectors at the tree's widths and reaches again**, not a guard on the fixture, by (b) above:
`random_vector` redraws every value the four bounds read, so its base gives only names, widths and reaches, and on the
tree's base those follow `src/` with nothing to re-derive; the fixture stays the plants' base alone. The 400 vectors
are drawn around `vector_of`'s reading of the working sources, and each is checked to hold the tree's names, widths and
reaches (`shape_of`). Planted differences, each in a scratch copy of HEAD's `src/evaluation.cpp`: `outpost_reach`'s
last element 15 to 16 (outposts weigh 0 at HEAD, so the tree's own vector exercises no outpost reach), and
`threat_push_mg` widened to five cells. S384's script on each: green, its draws at the fixture's reach and width.
S396's: green, its draws at the tree's. The guard red: S396's script with both draws put back on the fixture
(`random_vector(fixture_vector(), rng ...)`) reads 400 failures on each planted tree, `random vector 0 is not drawn at
the tree's names, widths and reaches` first, and 0 on HEAD's tree, where the shapes are equal (the check bites once a
tree moves). What the draws buy, with a model that caps an outpost's count at `MEN` (`extremes([[v]] * min(r, MEN))`),
invisible at the fixture's reaches: S384's script green on the planted reach, S396's 553 failures there, S396's green
on HEAD's tree. On HEAD and on the refit tree the 300 draws around the tree read the same model, S368 form and form
before S368 as around the fixture, 0 of 300 differing; the arrays that differ on the refit (15, piece values and king
safety among them) are ones the four bounds do not read.

**Accept (4): `plants` names the cause**, not planted from the fixture: a plant is one array over TREE's constants,
which `accept3` and `S126_refit.sh feasible` compile it over, and an edge searched on another base is not that base's
edge -- the fixture's eight headers read over the refit's constants all still give their named outcome, but six of
them are no longer at their stated smallest value, the value one below landing too (the two psqt plants are, each
header carrying its whole table), where `plants.txt` states each value the smallest (corrected and recomputed after
the fast check, below; the first pass wrote that six do not land as named); and on such a tree `accept3`'s first
case, the tree's constants under both forms, cannot hold. `plants_cmd` refuses before `plant_specs`, naming each
bound the form before S368 refuses at the tree's constants: every bound has a `between` plan whose start keeps that
form at or above the tree's (0 exceptions over 402 vectors x 4 plans: the fixture, the refit, the 400 draws), so each
bound named has no edge. On the refit tree: `refused: <tree>'s constants (working sources) are past the form before
S368 already (stage_one_bound 40759, stage_one_with_mopup 43123, over 32767): ...`, nothing written, where the script
printed `refused: no edge in [43, 65536]`. First guard, replaced after the fast check (below): the self-test runs
`plants_cmd` on its scratch copy of the tree's sources with `passed_king_own_mg` at 1000 (2 x 15 x 7 x 1000 under the
form before S368, past 32767 on any tree) and requires that refusal, nothing written; red with the refusal disabled (`if over:` to `if False:`): 1 failure, `plants refused a tree past the form
before S368 as: psqt_fits_packed_between: at 1024 S368's form refuses [...] too`. Not handled: a plan whose raised
start alone crosses a form the tree's constants hold still refuses with `smallest`'s message; no recorded vector
reaches it.

**Accept (5).** Every assertion `self_test` made at the step's start is made after it: the snippets, `space_reach`,
model against form and S368's form under the one before on the tree's constants, the same two over the 300 draws of
seed 368 with the same messages (around the tree, reading as around the fixture on both trees), the eight plants'
checks on the fixture, the applier's write-back and its three-wide refusal; added are the shape check on the 400
draws, the 100 pawn-free draws' checks, the precondition, and `plants`' refusal. No golden number is added: 100, the
seeds and 1000 are inputs, the precondition is a floor of one, and the 41 the tally prints is not asserted. The eight
edges on the fixture, by `plant_specs`, equal `S368_plants/plants.txt`'s value, S368 and before columns, 8 of 8, and
`plants` on HEAD's tree writes the eight `S368_plants/` headers byte for byte and every row of its `plants.txt`. Green:
HEAD's tree 0 failures, 41 of 100, 2.61 s (1.87 s before; ctest's timeout is 60 s); the refit tree, the working
`src/` of `chesso-s126r` (sha256 `af09e515...`, `ca048b8b...`, `825dbc1c...` for `eval_tables.hpp`, `evaluation.cpp`,
`evaluation.hpp`) copied to scratch, 0 failures, 41 of 100, 2.61 s.

**Accept (6).** The TESTS gate in this worktree, both directories configured as `DEV_MANUAL.md` says, the machine idle
and no engine process alive: 78 of 78 in `build`, 78 of 78 in `build-tune`, none skipped, `test_s368_bounds` 2.65 s and
2.62 s, the format check silent (`CLANG_FORMAT_MAJOR=22`). `tools/plan_prose_check.py` in its five modes and bare, and
on this file, flags nothing; `tests/test_plan_citations.py` green.

**Documents.** `adocs/data/README.md`: the reader's row and the fixture's. `DEV_MANUAL.md`: checked, unchanged (its
section lists no `plants` command and says nothing of the self-test's vectors). `MANUAL.md`: checked, unchanged (no
UCI surface moved). `tests/CMakeLists.txt` unchanged though its comment says ~2 s for what now takes 2.6 s and names
neither the pawn-free draws nor `plants`' refusal: still true, outside `touches:`.

**Leads, not taken.** A new array the closed forms read would raise a `KeyError` in the plants, the fixture lacking
it, and the fixture cannot be re-derived at a later commit (above); `random_vector`'s list of arrays is kept by hand,
so an array added to the four bounds and not to it is drawn at the tree's value in every vector.

## After the fast check, 2026-12-05

Written at 19:33 CET. The review found accept (4)'s first guard blind to its own cause: `passed_king_own_mg` at 1000 is
past S368's form too (15 x 7 x 1000), so a refusal read through S368's form passes it. **Two survivors**, seen on the
script as handed back, 0 failures each on HEAD's tree and on the refit tree: (A) `plants_cmd`'s `before =
refit.before_s368_of(w)` to `before = closed(w)`, with which `plants` on the refit tree prints `refused: no edge in
[43, 65536]` again; (B) the refusal's list cut to `stage_one_bound` (`for n in ("stage_one_bound",)` for `for n in
BOUNDS`), which names `stage_one_bound 40759` alone there. `plants_cmd` already names each bound over, as this record
says; only the guard changed.

**The new guard.** The scratch copy gets every array the four bounds read at zero (`BOUND_ARRAYS`: the list
`random_vector` drew from, now named once, its order kept, 0 of 400 draws differing on either tree), mop-up's kings
weight at 1, and `passed_king_own_mg` at 200, then at 1000. No reach, width or constant of the tree then moves a bound
(zeros times any reach; a king's distance and mop-up carry their own counts), and both trees read the same: at 200
S368's form holds (`stage_one_bound` 21000) and the one before refuses (42000, `stage_one_with_mopup` 42012), a refit's
case; at 1000 both refuse (105000; 210000, 210012). Each case checks first what the planted tree reads (as planted;
S368's form holding at 200, not at 1000; the form before refusing exactly `stage_one_bound` and
`stage_one_with_mopup`), then that the refusal carries `already (<bound> <value>, ..., over 32767)` with each bound the
form before refuses at its value, and only those, nothing written. The fixture was not planted instead: its widths
would have to equal the tree's, the tie accept (3) declined. No golden: 200, 1000 and 1 are inputs whose readings are
checked before `plants` is asked, and the expected list is computed by `before_s368_of` on the read-back vector.

**Runs** (hand-back `S396_checks.txt`, sections 12 to 16). (A): 2 failures on each tree, at 200 `refused as no edge in
[200, 65536]`, at 1000 S368's values named. (B): 2 failures on each, `stage_one_bound` named alone. The precondition
red with the between case planted at 400 (S368's form refuses it): 1 failure. The first pass's four mutants, on both
trees: `groups`' reach cut to `high` 41, `mopup_terms` returning `above` 41, the draw rule's zeroing disabled 1, the
refusal disabled 2 (1 under the first guard, which had one case). Unmutated: 0 failures, 41 of 100, on HEAD's tree in
2.80 s (interleaved with the script as handed back: 2.95, 2.86, 2.80 s against 2.71, 2.63, 2.59 s) and on the refit
tree in 2.83 s. `plants` on HEAD's tree writes `S368_plants/` byte for byte, every `plants.txt` row equal, the edges
1024, 2019, 48, 142, 356, 1891, 908, 1991, 8 of 8 S368's; on the refit tree it refuses as before, nothing written.
`test_s368_bounds` green in `build` and `build-tune` (3.51 s and 5.16 s, during another worktree's build, load 4.3);
format silent; `plan_prose_check.py` in its five modes and on this file, and `tests/test_plan_citations.py`, green.

**The corrected wording (accept (4) above), recomputed.** Each of `S368_plants/`'s eight headers read over the refit's
working constants, its named outcome tested at its value and at the value one below: 8 of 8 give it, and 6 of 8 give
it one below too, every plan but the two psqt ones; over HEAD's constants 8 of 8, all at their smallest. Planting from
the fixture would write headers that do what they say, not at the smallest value `plants.txt` claims, and
`accept3`'s first case still cannot hold there: the choice stands, on that ground.

**Documents.** `adocs/data/README.md`'s `S368_bounds.py` row says what the guard plants. `DEV_MANUAL.md` and
`MANUAL.md` checked again, unchanged. `tests/CMakeLists.txt` unchanged (its ~2 s is now 2.8 s).
