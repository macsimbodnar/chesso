id:         S352
goal:       datagen labels a checkmate delivered on the hundredth halfmove a win, as the laws and the search already do
accepts:    (1) `tests/test_audit_datagen_mate_on_hundredth.cpp`, red at `d10092f` (0.5 where 1.0 is the law), is registered under the fast label with `../tools` on its include path and green; (2) `terminal_result()` asks for mate before the clock, and stalemate and the other draws are read in the laws' order, each by a case; (3) the recorded corpora are counted, not regenerated: how many games of S122's regenerated corpus and of S083's end on a position the old order mislabelled, by replaying their final positions through both orders, with the count and the share of rows it touches; (4) if the count is not zero the step says what the rows are worth against DEC-349's 19.74 % and proposes, without doing it, whether S126's corpus should drop or relabel them; (5) a corpus generated after this step differs from one generated before it only in those games, shown on a small fixed-seed run; `tools/datagen`'s seed-to-games mapping is otherwise unchanged; (6) both gated builds green
touches:    tools/datagen_rules.hpp, tools/datagen.cpp, tests/test_audit_datagen_mate_on_hundredth.cpp, tests/CMakeLists.txt, tests/test_datagen.cpp (accept (2)'s cases, beside S331's), adocs/data/, DEV_MANUAL.md
excludes:   regenerating any corpus; `tools/datagen.cpp`'s library-drawn move choice, left as it is by DEC-359
decisions:  DEC-349, DEC-359, DEC-171, DEC-142
closes:     2026-12-01_adversarial-F06
blocks:
paused_by:
author:     coordinator (Claude Opus 5.5); implementer: one Opus 5.5 subagent
done:       2026-12-01 -- (1) the audit test registered and green in both builds, red on the unfixed header `CHECK( 0.5 == 1 )` (`adocs/data/S352_red.txt`); (2) `terminal_result()` reads no legal move, material, clock, repetition, a case a kind in `tests/test_datagen.cpp`, only the mate on the hundredth halfmove red on the old order, six planted mutants each killed, every position python-chess's (`S352_positions.txt`); (3) not countable as written, the corpora keeping no final position: S122's bound is at most 9 games, 1817 of 18786043 root rows and 414 of the prepared corpus's 6307294 (0.0066 %), and S083's corpus cannot be counted (`S352_count.txt`; the accept's amendment is the coordinator's decision); (4) priced against DEC-349's 19.74 %, about 3000 times less; proposed that S126 neither drops nor relabels; (5) 12000 games on one seed differ in 6 games' labels and nothing else, all six inside the count's bound, five confirmed mates with the clock at 100; 2400 games and 120 at S122's settings identical (`S352_compare.txt`); (6) fast label 63 of 63 in `build` and `build-tune`, format clean, run twice; bench 4707943, the parent's. The `fifty-move:` summary line written in phase A dropped on the coordinator's ruling. After the fast check, `S352_compare.sh` makes BEFORE and AFTER absolute before each run's `cd`, so its recorded relative command reproduces: a 2-game `small` run with relative paths failed before the fix (datagen exit 127) and held after. No Debug self-play: no `make_move`, generator or search change. Implemented by an Opus 5.5 subagent.

## Why

`adocs/audit/2026-12-01_adversarial.md`, F06, observed: `tools/datagen_rules.hpp` tests the fifty-move clock before mate, so a mate on halfmove
100 is labelled 0.5. `2026-08-22_adversarial-F03`'s rule is in the search and not in datagen. It is the same kind
of defect as DEC-349's, a label that is not the game's result under the laws, and S126 is about to fit every
constant on a corpus this datagen wrote: the count in accept (3) says whether it matters there. Filler under
DEC-171 unless that count says otherwise.

## 2026-12-01: the order, the cases, and what the corpora can say (Opus 5.5 subagent, briefed by the coordinator)

Written in two phases around S267's timed match: phase A wrote, unbuilt; phase B, from 13:45, built, observed and ran.

**The fix**, `tools/datagen_rules.hpp` `terminal_result()`: no legal move first, mate scored for the side that gave it
and stalemate 0.5 (FIDE 5.1.1, 5.2.1; 9.6.2 puts a mate above the move-count rule); then insufficient material
(5.2.2); then the fifty-move clock; then the repetition. The clock stays ahead of the repetition so `recurred` keeps
S331's meaning: it stays false where the clock or the material decides. Moving mate and stalemate ahead changes no
game's `recurred`, since a datagen game ends at its first position with no legal move. Both orders end a game on the
same set of positions, so no game's moves change; only the value at a mate with the clock at 100 does (a mate is never
insufficient material, S162's enumeration in `src/search.cpp`, and never a repetition, for the same reason as
`recurred`). `tools/datagen.cpp` is the parent's.

**A summary line, written and dropped.** Phase A added a `fifty-move:` line to `datagen`'s closing lines, counting the
games the rules end on a mate with the clock at 100. The coordinator ruled it stays only if a test reads it and
`DEV_MANUAL.md` describes it. No test can read it for what it says without a game that ends that way, and `datagen`
has no start position, so that game would be a seed chosen for it: a golden that moves with every engine change
(DEC-142), the road S331 refused for its own red test. A test of the line's format alone would not test the count.
Dropped: `tools/datagen.cpp` and `DEV_MANUAL.md` carry nothing of it, and accept (5)'s compare finds the changed
games by their labels and holds them against the count's bound instead.

**The cases**, `tests/test_datagen.cpp` (accept (2); `touches:` widened to it, the home of S331's cases): a mate before
the hundredth halfmove for each side; a mate on it, Black's, the mirror of the audit's White one; a stalemate at clock
0 and at 100; the clock alone at 100 (the audit's position with the rook to b1, not a8); material that cannot mate;
and the clock read before the repetition, `recurred` false where the clock decides and true at clock 4. Every
position is a tool's: `adocs/data/S352_positions.py`, python-chess 1.11.2, output `adocs/data/S352_positions.txt`,
re-run in phase B byte-equal -- the four mates CHECKMATE with the expected winner, the stalemates STALEMATE, the rook
to b1 9 legal moves and FIFTY_MOVES, the knight INSUFFICIENT_MATERIAL, the start position at clock 96 20 legal moves;
in the tests each is also held by the engine's own generator (`legal_moves()`, `is_check()`) before it is asserted.

**The audit test** is registered in `tests/CMakeLists.txt` with `../tools` on its include path. Its assertions are the
audit's; its header comment now says it is registered and what S352 observed.

**Red, observed** (`adocs/data/S352_red.txt`). The staged diff to `tools/datagen_rules.hpp` and `tools/datagen.cpp`
saved to `.tuning/coord/S352/fix.diff` (sha256 `f18500f7...`), reversed in the worktree with `git apply -R` (both files
`cmp`-equal to `81db9a3`'s), the two tests and `datagen` built Release into `.tuning/coord/S352/build-red`, the diff
applied again (`git diff` empty). No stash.

```
test_audit_datagen_mate_on_hundredth.cpp:66: ERROR: CHECK( terminal_result(&game) == 1.0 ) is NOT correct!
  values: CHECK( 0.5 == 1 )
[doctest] test cases: 1 | 0 passed | 1 failed | 0 skipped

TEST CASE:  a mate on the hundredth halfmove is the mating side's too
test_datagen.cpp:198: ERROR: CHECK_EQ( terminal_result(&game), 0.0 ) is NOT correct!
  values: CHECK_EQ( 0.5, 0 )
[doctest] test cases:   8 |   7 passed | 1 failed | 0 skipped
```

Only the mate on the hundredth halfmove is red on the old order, as written down before the build: the other five new
cases hold under both orders. That they test anything is shown by six mutants planted one at a time into the fixed
header, each killed: stalemate scored as mate (both stalemate subcases, `CHECK_EQ( 1, 0.5 )`), the clock test removed
and the clock read as `> 100` (the clock-alone case and the repetition case, `-1` for `0.5`), the material test removed
(`-1`), the mate's sign flipped (both mate cases and the audit test), and the repetition read before the clock (the
repetition case's `CHECK_FALSE( recurred )`). The header restored after, `git diff` empty.

**Green**: `cmake --build build -j8 && ctest --test-dir build -L fast --output-on-failure && cmake --build build-tune -j8
&& ctest --test-dir build-tune -L fast --output-on-failure && ./clang-format.sh --check` with `CLANG_FORMAT_MAJOR=22`:
63 of 63 in each build, the format check clean, 547 s with both builds from cold, another agent building beside it.
`build/src/chesso bench`: **4707943 nodes**, the parent's; the step touches no `src/`.

**Accept (5), the fixed-seed pair** (`adocs/data/S352_compare.sh`, `S352_compare.py`, `adocs/data/S352_compare.txt`):
the parent's datagen and the step's, `--leaf root,qs --nodes 2000 --threads 12 --seed 2027352000 --quiet-limit 30000
--resign-plies 100000`, adjudication off so won games play to their end. At 2400 games (45 s a run) no game changed.
At 12000 games (235 s and 233 s) **6 games changed, 3 to 1.0 and 3 to 0.0**, 1236 labels in each leaf, every one in
those games; every other row of both leaves is the same bytes in the same order game by game, the games files the
same but for the six results, the logs' settings, filter, leaf, coverage and walk lines the same, and the
`repetition:` line moved only by those six, all of which had recurred. All six are in the count's bound over the
before run; counted again at depth 6, five have a line of reversible moves from their last row to a mate with the
clock at 100 whose result is their new label (gaps 5 and 6, queen against bare king), the sixth stays unresolved at
eight plies. At S122's settings, 120 games (77 s and 78 s), no game changed and the files are the same. So the seed
plays the same games under both orders, and the order moves the label of a game that ends on a mate with the clock at
100 and nothing else.

**Accept (3): the corpora keep no final position, so the count is an upper bound.** No corpus holds a game's last
position or its moves: `datagen` writes no row for a position the rules end the game on, nor for one whose search
found a mate, and no move list. So the final positions cannot be replayed through the two orders, and no corpus is
regenerated to make it possible (excluded). `adocs/data/S352_count.py` replays instead every final position the
records leave possible, and `adocs/data/S352_count.txt` holds both readings.

*S122's regenerated corpus*, 150000 games, from its root leaf and `games.tsv`: of the 50006 games scored 0.5, 397
stopped at `--max-plies` (their last position never read by `terminal_result()`, so neither order labelled it); 40868
are cleared because the clock cannot have stood at exactly 100 at their end ply (the last root row's clock plus the
plies after it is not 100); 8732 are cleared because no line of reversible moves from the last root row to the end ply,
through positions the rules do not end, reaches a mate, by python-chess; **9 are possible**, each two plies past its
last row, and none is unresolved. **Bound: at most 9 games, 1817 of 18786043 root rows (0.0097 %); in the prepared
corpus S126 would read, `prepared/corpus.tsv`, at most 414 of 6307294 rows (0.0066 %); in the held-out qs view, 0.**

What it bounds: the games of S122's corpus that the order before S352 can have scored 0.5 where the laws score a mate,
and the rows carrying such a label. What it does not: which of the 9 were mates -- each is a game whose last root row
admits a two-ply line of reversible moves to a mate with the clock at 100, not a game shown to have played it, so the
true count is somewhere from 0 to 9; the side sample under `.tuning/s122/sample/`, whose rows are qs leaves with no
root leaf beside them; and the 397 games that ran out of plies, whose labels the order does not set (see below).

*S083's corpus*, S082's pool: no games file, since S082 predates S331's `--games-out`, so no end ply is known and no
game can be cleared. Its bound is every game scored 0.5, 81740 of 149998 games and 3364440 of the 6226944 rows of
`cand_6226944_s1.tsv`, which is true and empty. For S083 the count is not possible from its records. The nearest
figure is S122's bound read as a rate, at most 9 games in 150000 at the same node budget; S082's games ran under the
two-fold rule and `--quiet-limit 1000`, which is the difference, so that is an estimate and not a bound.

**Accept (4).** The bound is not zero, so it is priced. At most 0.0066 % of the prepared corpus's rows and 0.0097 % of
the pool's root rows can carry this order's wrong label, against DEC-349's 19.74 % of root rows under the two-fold
rule, which is about three thousand times more than the bound in the corpus S126 would read; the held-out view holds
none. The proposal, which this step does not carry out, is that S126 neither drops nor relabels them. Relabelling
needs to know which of the 9 were mates, which the records cannot say; dropping 414 rows changes the prepared
corpus's sha256, which S122's records and S126's research pass name, for a share no held-out loss can resolve. If S126
re-prepares its corpus for another reason, the 9 games' ids (`S352_count.txt`) are a free filter to apply then.

**The amendment, for the coordinator's decision.** Proposed sentence: *S352's accept (3) is met by an upper bound and
not a count: the corpora keep no final position or move list, so `S352_count.py` clears every game of S122's corpus
whose clock cannot have stood at 100 at its end or from whose last root row no line of reversible moves reaches a mate,
leaving at most 9 games and 414 of the prepared corpus's 6307294 rows (0.0066 %); S083's corpus, which has no games
file, cannot be counted, and no corpus is regenerated.*

**DOCS.** `DEV_MANUAL.md`'s datagen section takes the order, what it was until S352, and the two scripts; `MANUAL.md`
does not describe datagen and needs nothing. `specs.md` does not state datagen's order.

**Found, out of scope, proposed as a new step:** a game that runs out of `--max-plies` ends on a position
`terminal_result()` never reads -- the loop plays its last move and stops -- so a mate delivered on the last allowed
ply is scored 0.5 under either order. S122's corpus has 397 such games scored 0.5; `S352_count.py` counts them apart.
