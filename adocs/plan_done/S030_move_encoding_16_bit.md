id:         S030
goal:       move_t drops the moving piece and becomes 16 bits
accepts:    perft node counts unchanged; identical tools/search_bench.py node counts and best moves against the preceding commit, or an SPRT verdict where the tree changes (INV-6); the speed change measured against the benchmark's own reported resolution and the keep-or-revert call made from that number — a zero is recorded as zero and does not block completion; the opening book and UCI layer still round-trip every move
touches:    the encoding macros, src/bitboard.cpp, move ordering, the opening book, the UCI layer
excludes:
decisions:  DEC-266
closes:
blocks:
paused_by:
done:      2026-12-10, retired by the owner's decision (DEC-417) on S345's ranking, no code lands: the move list does not miss (its code holds under 0.1 % of the modelled cycles in L1 misses), a 16-bit move leaves the table entry at 18 bytes, and the guessed worth of 0 to +0.5 % sits at and under the A/A floors DEC-266 reads a timing against. If a later profile on the network engine finds the move's width matters, the step is rewritten from this file. `DEV_MANUAL.md` and `MANUAL.md` checked, no change.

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

## Amended 2026-12-06 by S345 (3): nothing on the profile for it to save; proposed retire

Written by S345 (`adocs/data/S345_profile_audit.md`). No `accepts:` line is rewritten.

- **The traffic this step halves does not miss.** On `02c12ad` (callgrind, simulated caches): the selection sort,
  the move list's largest reader, holds 0.38 % of bench's L1 data misses and none of its LL misses, and it reads
  `scores[]` (int, which this step leaves alone) more than `moves[]`; the generator's store into the list is 0.54 %
  of the L1 misses. All L1 data misses together are 3.0 % of bench's modelled cycles, so the list's part is under
  0.1 %. pos11 reads the same: 0.33 %, 0.58 % and 3.0 % (`adocs/data/S345_profile_reading.txt`, the misses table,
  and `S345_profile_detail.txt`).
- **The table gains nothing.** A 16-bit move makes the entry 18 bytes, still three to a 64-byte cluster.
- **The cost side is real.** `MOVE_PIECE`'s reads become loads from `board->squares` at the history and countermove
  sites, and the six areas and the promotion trap below stand.
- **Its worth, a guess, not derived: 0 to +0.5 %**, at and under the A/A floors of the six sessions S345's audit
  cites (0.14 to 0.78 %, the floor DEC-266 reads a timing against), so a timing may not resolve it, against a risk
  the section below calls medium and wide. Its basis: the misses it could save are under 0.1 % of the modelled cycles; the narrower stores
  and swaps are not costed, and the new loads from `board->squares` count against it. **Rank: last of four** in S345's list. **Proposed: retire, by a decision**; nothing in the profile asks for it
  in phase two either, since the network's accumulator is fed by `make_move`'s piece changes, not by the move's
  width.
