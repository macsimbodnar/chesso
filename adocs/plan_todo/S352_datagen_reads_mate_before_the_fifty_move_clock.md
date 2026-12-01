id:         S352
goal:       datagen labels a checkmate delivered on the hundredth halfmove a win, as the laws and the search already do
accepts:    (1) `tests/test_audit_datagen_mate_on_hundredth.cpp`, red at `d10092f` (0.5 where 1.0 is the law), is registered under the fast label with `../tools` on its include path and green; (2) `terminal_result()` asks for mate before the clock, and stalemate and the other draws are read in the laws' order, each by a case; (3) the recorded corpora are counted, not regenerated: how many games of S122's regenerated corpus and of S083's end on a position the old order mislabelled, by replaying their final positions through both orders, with the count and the share of rows it touches; (4) if the count is not zero the step says what the rows are worth against DEC-349's 19.74 % and proposes, without doing it, whether S126's corpus should drop or relabel them; (5) a corpus generated after this step differs from one generated before it only in those games, shown on a small fixed-seed run; `tools/datagen`'s seed-to-games mapping is otherwise unchanged; (6) both gated builds green
touches:    tools/datagen_rules.hpp, tools/datagen.cpp, tests/test_audit_datagen_mate_on_hundredth.cpp, tests/CMakeLists.txt, adocs/data/, DEV_MANUAL.md
excludes:   regenerating any corpus; `tools/datagen.cpp`'s library-drawn move choice, left as it is by DEC-359
decisions:  DEC-349, DEC-359, DEC-171, DEC-142
closes:     2026-12-01_adversarial-F06
blocks:
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-01_adversarial.md`, F06, observed: `tools/datagen_rules.hpp` tests the fifty-move clock before mate, so a mate on halfmove
100 is labelled 0.5. `2026-08-22_adversarial-F03`'s rule is in the search and not in datagen. It is the same kind
of defect as DEC-349's, a label that is not the game's result under the laws, and S126 is about to fit every
constant on a corpus this datagen wrote: the count in accept (3) says whether it matters there. Filler under
DEC-171 unless that count says otherwise.
