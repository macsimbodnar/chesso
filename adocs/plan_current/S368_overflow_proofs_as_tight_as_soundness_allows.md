id:         S368
goal:       the compile-time overflow proofs of stage one and mobility are tightened to what a board `load_FEN` accepts can reach, so a fit the engine can hold is not refused by slack in the proof, with no play-time code moved
accepts:    (1) `src/evaluation.cpp`'s `stage_one_bound`, `stage_one_with_mopup` and mobility asserts bound by each side's men adding one cell of a half (N x (highest or 0 - lowest or 0), and 15 men a side over one half's four mobility tables in place of 32 x the largest of either half) and by one man a square (the fifteen largest per-square maxima and minima over the five tables, the pawn's rank 1 and 8 cells included or asserted zero, since a promotion passes through a pawn on the eighth rank), each argument stated beside its assert with the `evaluate()` accumulation order it relies on cited, every partial sum bounded and not only the last; (2) every reader and snippet that repeats a bound follows in the same change (`adocs/data/S101_screen.py`, `S123_screen.py` and `S125_screen.py` `headroom`, `adocs/data/S126_refit.py` `bounds`, `shares` and `tight`, the tuner's emitted snippets), and `feature_audit`, the headroom readers and `adocs/data/S126_refit.sh feasible` agree with the compiler on HEAD's constants and on S126's main candidate and trials; (3) HEAD's constants compile under both the old and the new forms, and a planted header between the two forms compiles under the new form only, seen; a planted header past the new form fails by name; (4) `chesso bench` and `tools/search_bench.py`'s streams are identical to the parent's (INV-6), no line that runs at play time is touched, both gated builds and the fast suite green, `tools/gate_extra.sh`'s sanitizer stage run on the result; (5) `adocs/specs.md` and `DEV_MANUAL.md` state the bounds as the code proves them
touches:    src/evaluation.cpp (asserts and their constexpr helpers only), src/eval_tables.hpp (the same), adocs/data/S101_screen.py, adocs/data/S123_screen.py, adocs/data/S125_screen.py, adocs/data/S126_refit.py, tools/tuner.cpp (emitted snippets), tools/feature_audit.cpp, adocs/specs.md, DEV_MANUAL.md
excludes:   widening the packed halves; refusing a ninth pawn in `load_FEN`, a UCI-surface change that would tighten stage one further and is reported, not made; any change to a fitted constant; any change to what `evaluate()` computes
decisions:  DEC-380, DEC-379, DEC-371, DEC-171
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185)
done:

## Why

S126's phase 4, 2026-12-01 (`adocs/data/S126_paste_proofs.txt`, `adocs/data/S126_paste_headroom_shares.txt`). The
proofs that the packed evaluation cannot overflow count 2N times the largest magnitude where each side adds one cell
per man, and fifteen times the best square where one man stands on a square. Read tighter and still soundly, stage
one is 18913 at HEAD where the source proves 27929, and mobility 6353 where it proves 7521: every array can grow by
1.17 from HEAD under the proofs as written and by much more under the tight ones. The first trial fit the engine
could hold sat 497 under the limit. A proof change is behaviour-neutral (INV-6) and owes no match. Lands before the
refit's candidate is chosen if the choice needs the room, otherwise as filler.
