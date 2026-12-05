id:         S384
goal:       `adocs/data/S368_bounds.py --self-test` plants its eight accept (3) headers on a fixed vector, 5c695bf's constants held as a fixture beside the script, so that the self-test holds on any tree whose own constants pass S368's form, the refit's paste included
accepts:    (1) the failure first, observed and not assumed: on S126's staged tree (T0's paste on 20a120a) `test_s368_bounds` reads `refused: no edge in [43, 65536]` in both gated builds, and the record names which plans refuse (`stage_one_bound_between`, `stage_one_with_mopup_between`) with the form before S368 at the tree's constants (40759 and 43123 against `HALF`, 32767); (2) `self_test` takes the base it plants on from a fixture written once from 5c695bf's constants by a stated command (S368's own reader, `vector_of` over a `git archive` of 5c695bf, run by hand), the fixture's sha256 named in the script and checked on every run, nothing read from git at test time (the test's "no git" stays true); (3) the checks of the tree's own constants stay on the tree: `enumerated` against `closed`, and S368's form never above the form before it, over the working sources as now, and the 300 seeded random vectors drawn around the fixture as now around the tree; (4) the eight plants land where they say on the fixture, `between` and `past` alike, read by the same `plant_specs` rules, and their headers read back through `weights_of`; (5) green on HEAD's tree and on the staged refit both, the staged refit read in a scratch copy, never by editing a delivered tree; (6) no check relaxed or removed: every assertion `self_test` makes today is made after it, on the base the step names for it; (7) `test_s368_bounds` green in both builds, the `fast` label green, the format check clean
touches:    adocs/data/S368_bounds.py (`self_test`, a fixture constant), a new fixture file under adocs/data/ (5c695bf's vector), tests/CMakeLists.txt only if the registration's comment states the base
excludes:   the four closed forms and the static_asserts they mirror (S368's, sound); `plant_plans`' eight plans and `smallest`'s bisection, which are right on a base that passes the form before S368; `S126_refit.py`'s `before_s368_of` and its readers; any change to src/
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185), 2026-12-05
done:       2026-12-05 -- red seen first on S126's staged tree (`162777c` with the staged paste, sha256 `2dc8a2fb...`, in a scratch worktree): the registered command read `refused: no edge in [43, 65536]`, `stage_one_bound_between` and `stage_one_with_mopup_between` refusing at the form before S368's 40759 and 43123 against 32767, as expected; `self_test` plants and draws its 300 random vectors on `adocs/data/S384_fixture_5c695bf.json`, 5c695bf's constants by `vector_of` over a `git archive`, sha256 `42ad3d2f41fd888ac17c4f6e99de0ac7b4d5083587411da412b75f61c019cf93` named as `FIXTURE_SHA256` with its command and checked every run, no git; the tree's checks stay on the working sources, no assertion dropped; the eight edges on the fixture equal S368's `plants.txt` with both forms' values and their headers are `S368_plants/`'s files byte for byte; green on 84d1181's tree and on the staged tree, the script and fixture copied over a scratch copy; eight mutants killed (`before_s368_of` twice, `closed`, `enumerated`, `header_text`, `weights_of`, `smallest`, the fixture by its sha256), one survivor older than this step reported (the model's mop-up reach); `plan_prose_check.py` in its five modes and `tests/test_plan_citations.py` green; not run here: `./clang-format.sh --check` (no clang-format 23 on the machine, no C++ touched) and the fast label in the built trees (nothing built; the coordinator's gate); `DEV_MANUAL.md` and `MANUAL.md` checked, neither changed; touched though `touches:` does not name it: `adocs/data/README.md` (the reader's row amended, the fixture's row added); `tests/CMakeLists.txt` unchanged, its comment names no base for the plants

## Why

Found at S126's paste chain, 2026-12-04, on the staged tree: T0's decided round pasted on 20a120a. Filler under
DEC-171: it reaches no play and moves no reported score, but every commit is green, so it is closed **before an H1 on
S126 lands** (the coordinator's ruling 4 of 2026-12-04, recorded as DEC-393). S126's SPRT plays over it and names it.

**What is wrong.** `self_test` in `adocs/data/S368_bounds.py` reads the tree's own constants (`tree_sources` over the
working sources, then `vector_of("HEAD", ...)`) and hands them to `plant_specs`. For each `between` plan `plant_specs`
asks `smallest` for the least value at which the form before S368 (`S126_refit.py` `before_s368_of`) refuses its bound,
searching upward from the array's own largest entry; `smallest` refuses when the predicate already holds at its low end.
That holds on 5c695bf's constants, whose form before S368 is under `HALF`. It cannot hold on a tree S368 exists to
admit: a vector the old form refused and S368's form holds is already between the two forms, and raising one array from
there finds no edge. On T0's paste the form before S368 reads `stage_one_bound` 40759 and `stage_one_with_mopup` 43123,
S368's form 29612 and 29612, `HALF` 32767; `plant_plans`' `stage_one_bound_between` starts at 43 and
`stage_one_with_mopup_between` at 149, each with its predicate true at the start, and the self-test exits
`refused: no edge in [43, 65536]`. The other six plans find their edges. So the self-test is red on exactly the trees
the refit produces, and would be on the next refit's too.

**The fix this step proposes.** The plants are a test of the readers, not of the tree's constants, so they need a base
that sits under the old form and not the tree's: 5c695bf's vector, the constants S368 was written against, held as a
fixture with its sha256. The tree's own constants keep the checks that are about the tree.

**Beside it.** `adocs/data/S368_plants/` already holds accept (3)'s eight headers as files, written by `S368_bounds.py
plants` at `77e5fe7`'s constants with each plant's two forms' values in `plants.txt`: the step reads whether those files
or 5c695bf's vector are the fixture, and says which.

**Unmeasured.** Whether any plan's edge on 5c695bf's fixture differs from the edge S368 recorded for its accept (3)
(S368's step file has the values); the step reads that first and says so.

## Work

**The red, first.** The staged tree is `162777c` with S126's staged paste applied (`S126_candidate_T0.diff`, sha256
`2dc8a2fb...`), in a scratch worktree; its `src/` and the three readers equal `20a120a`'s. `test_s368_bounds` is
`python3 -I adocs/data/S368_bounds.py --self-test` in both builds, nothing built, so the script run there is the
observation: `refused: no edge in [43, 65536]`, exit 1. Per plan: `stage_one_bound_between` (start 43) and
`stage_one_with_mopup_between` (start 149) refuse, each predicate already true at its start; the form before S368 reads
40759 and 43123, S368's 29612 and 29612, `HALF` 32767, the step's values. The other six find edges (1024, 2072, 87,
1824, 902, 1923).

**Unmeasured and Beside it, read first.** On 5c695bf's vector all eight edges equal S368's `plants.txt`, and both
forms' values with them: 1024 (9398, 32768), 2019 (32781, 64608), 48 (22903, 32927), 142 (32773, 52667), 356 (18913,
32777), 1891 (32776, 51197), 908 (16531, 32769), 1991 (32776, 67425). The headers `plants`' rules write there are the
`S368_plants/` files byte for byte (sha256 equal, all eight). 5c695bf's constants are 77e5fe7's (S368 moved no constant,
INV-6) and HEAD's. **The base is 5c695bf's vector**, not the `S368_plants/` files: those hold one changed array each
and no base; `plant_specs` needs the whole vector to search from, to read `v - 1` and to hold every other bound, and
filling the rest from the tree is the failure itself. `plants.txt` stays the record the edges are compared with.

**The fix.** `self_test` reads `fixture_vector()`: `adocs/data/S384_fixture_5c695bf.json` (97 arrays, one a line,
`fixture_text`), refused unless its sha256 is `FIXTURE_SHA256`, the golden, with the command that re-derives it written
beside it (`vector_of` over a `git archive` of 5c695bf, run by hand; twice, the same bytes). The plants and the 300
random vectors stand on it; the snippets, `space_reach`, model against form and S368's form under the one before on the
tree's constants, and the applier, stay on the working sources. On both trees the 300 random vectors read the same
around the tree and around the fixture (0 of 300 differ): their widths and reaches are equal, so no random check moved.

**Teeth.** Mutants in scratch copies, each killed: `before_s368_of` with mop-up's reach dropped (refused, no edge from
149) and with psqt's 32 read as 31 (33 failures, random vectors); `closed` clipped at `HALF` (refused, no edge from
661); `enumerated` with a king's distance to 6 (579 failures); `header_text` a psqt row short and `weights_of` without
signs (the two psqt plants' read-back); `smallest` one past (every plant's smallest-value check); the fixture with
`psqt_mg[0]` plus one, refused by its sha256. **One survivor, older than this step:** the model's mop-up reach read
as its largest add only (`max(high, -low)` to `high`) survives here and at 84d1181's own self-test; no vector the test
draws has mop-up beside the pieces above stage one, nor a negative mop-up plant.
