id:         S030
goal:       move_t drops the moving piece and becomes 16 bits
accepts:    perft node counts unchanged; identical tools/search_bench.py node counts and best moves against the preceding commit, or an SPRT verdict where the tree changes (INV-6); the speed change measured against the benchmark's own reported resolution and the keep-or-revert call made from that number — a zero is recorded as zero and does not block completion; the opening book and UCI layer still round-trip every move
touches:    the encoding macros, src/bitboard.cpp, move ordering, the opening book, the UCI layer
excludes:
decisions:  DEC-266
closes:
blocks:
paused_by:
done:

## Amended 2026-12-01, DEC-266 and S345: how its speed is read, and what it competes with

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten.

- **The speed clause under 2 %.** Replaces the accepts' "the speed change measured against the benchmark's own
  reported resolution and the keep-or-revert call made from that number" wherever the change is under 2 %: the
  owner ruled on 2026-10-11 (DEC-266) that a behaviour-neutral speed verdict under 2 % on the workstation is read by
  S270's method -- both sides built padded; an A/A of byte copies in the same session; interleaved pairs on
  `bench 16` and S020's 300 positions with `tools/perf_counters` and hyperfine wall; a change counts only when its
  cycles intervals on both workloads and its wall interval clear that A/A's floor the same way, and it is credited
  if instructions move the same way, otherwise only if two layout perturbations of both sides agree; anything else
  is recorded as zero. The section below estimates 1 to 3 %, so the method covers most of the range. The accepts'
  "a zero is recorded as zero and does not block completion" stands, and so do the perft, INV-6 and round-trip
  clauses.
- **It competes with S345's findings** (`plan.md`'s Open entry; `2026-12-01_plan_adversarial-F12`). S345 ranks this
  step against a second profile audit's findings on expected gain over risk, each against DEC-266's floor, and the
  three low-priced steps at the end of the order are kept, retired or replaced on that reading. This step sits
  behind S345 in the Open list, and an entry's dependencies are the entries above it.

## Estimate and risk

1-3 %. The move list is `MAX_MOVES` entries touched at every node, so this
halves the traffic through it. Risk is medium and **wide rather than deep** --
it touches six areas. Do it when the surrounding code has stopped moving, which
is why it sits below the search work rather than above it.

The neutrality hazard is move ordering, which reads the field being removed:
`MOVE_PIECE` indexes `history_moves` and `counter_moves` in `score_move`, and
the killer, history and countermove writes in `negamax` index the same way.
**The sites are not all the same site and they do not share a remedy** -- this
is what the retired S058 and S079 corrected, folded in here by DEC-086.

- **Sites keyed on the move being scored** take `board->squares[MOVE_FROM(move)]`.
  The piece is still on the from-square at scoring time, so the substitution is
  exact.
- **Sites keyed on `prev_move`** cannot. `prev_move` has already been played, so
  its from-square is empty and its to-square holds the piece -- these take
  `board->squares[MOVE_TO(prev_move)]`, **and the promotion case is the trap**:
  after a promotion the piece standing on the to-square is not the piece that
  moved, so a countermove table keyed that way indexes a different row on the
  read than it did on the write. Either exclude promotions from the countermove
  key or key it on the promoted piece consistently on both sides.
- **The write site** is the countermove store in `negamax`'s fail-high block,
  which is keyed on `prev_move`; the read is in `score_move`. Both are named by
  symbol rather than by line, because S023 and S024 add to this set.

The site set is whatever `grep -n MOVE_PIECE src/` returns when the step
starts, not the list above. A slip changes ordering -- and so the tree -- with
perft still green, which is why the accepts carries the search_bench identity
clause and not perft alone.
