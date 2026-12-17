#!/usr/bin/env bash
#
# Fixture test for the two tools that sit on algebraic_to_move(): make_book and
# pgn_to_positions. S174, closing 2026-09-03_adversarial-F02.
#
# The parser's failure paths were `assert(false)` with no return, so in Release
# a token it could not parse became a fabricated move that make_move() applied.
# Observed at 1d8cbac: `1. e4!? e5 2. Nf3 Nc6 *` built a book whose first entry
# was the start position with move `a8a7`, reported `games cut short 0`, exited
# 0, and `dump` called it loadable; pgn_to_positions on the same line printed a
# FEN with a white bishop on a7 and exited 0. Six properties:
#
#   1. a clean game builds: exit 0, four entries
#   2. the same game with a suffix annotation builds byte-identically to it
#   3. a game with an unparseable token is refused: exit non-zero, no file at
#      --out, and the report names the token
#   4. --allow-cut-short turns the refusal into a report: exit 0, the game is
#      dropped from the bad token on, and the count says so
#   5. pgn_to_positions prints the same positions for the annotated line as for
#      the clean one, starting from the start position with `e2e4` and ending
#      with the position after the last move
#   6. pgn_to_positions on an unparseable token exits non-zero
#
# S178 added two more, over PGN import format (8.2.2.1): a move number
# indication may be glued to the move it introduces, `1.e4`, and a black
# indication `2...Nc6` may follow commentary.
#
#   7. a game written in the glued form builds byte-identically to the same
#      game written in export form
#   8. the same across a comment, a black indication and glued castling
#
# S173 added three more, over the atomic replacement of the destination.
#
#   9. a failed write leaves a pre-existing destination byte-identical and no
#      temporary beside it
#  10. a successful build replaces a pre-existing destination and leaves no
#      temporary
#  11. the cut-short refusal still precedes any write: a pre-existing
#      destination survives it untouched
#
# S200 added two more, over the rest of PGN 8.2.2.1 and over the message. White
# space may sit between the digits and the dots, so the dots reach the splitter
# as a token of their own; and a message that quotes the move alone matches many
# lines of a PGN where the token as written matches one. (Numbered 12 and 13:
# S200's file says 9 and 10, which S173 had taken by the time it ran.)
#
#  12. the whitespace form builds -- the dots alone are dropped, dots glued to
#      a move are split off it -- byte-identically to the export-form twin
#  13. a cut-short message quotes the token as the PGN wrote it, `2.Qxf7` and
#      not `Qxf7`
#
# S348 added two more, over 2026-12-01_adversarial-F01 and -F03: the parser
# returned castling without asking whether it was legal, and read `Qh4e1` as
# another queen's move. Each refusal now says why.
#
#  14. castling the position does not allow is refused by both tools: the
#      build names the token and the reason and writes nothing, and
#      pgn_to_positions on `O-O` from the start position exits non-zero and
#      prints no position
#  15. from a FEN tag with three queens on e1's lines, `Qh4e1` builds the book
#      entry h4e1, and `Qe1`, which names three moves, is refused as such
#
# S461 added one more. pgn_to_positions built its third column from the two
# squares alone, so `a8=Q` and `a8=N` both printed `a7a8`.
#
#  16. the third column is the move as UCI writes it: a promotion and an
#      under-promotion print `a7a8q` and `a7a8n`, a capture-promotion and a
#      Black under-promotion carry their letter too, in lower case, and every
#      other move, pawn captures and a push to the seventh rank among them,
#      carries none
#
# Everything happens in a throwaway directory. No engine is searched.
#
# Usage: test_make_book_tools.sh <make_book> <pgn_to_positions>

set -uo pipefail

make_book="${1:?path to make_book}"
pgn_to_positions="${2:?path to pgn_to_positions}"
failures=0

fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

for tool in "$make_book" "$pgn_to_positions"; do
  if [[ ! -x "$tool" ]]; then
    echo "FAIL: no executable at $tool" >&2
    exit 1
  fi
done

tmp="$(mktemp -d "${TMPDIR:-/tmp}/chesso-make-book.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT

write_pgn()
{
  printf '[Event "fixture"]\n[Result "*"]\n\n%s\n' "$1" > "$2"
}

write_pgn '1. e4 e5 2. Nf3 Nc6 *' "$tmp/control.pgn"
write_pgn '1. e4!? e5 2. Nf3 Nc6 *' "$tmp/annotated.pgn"
write_pgn '1. e4 e5 2. Qxf7 Nc6 *' "$tmp/illegal.pgn"
write_pgn '1.e4 e5 2.Nf3 Nc6 *' "$tmp/glued.pgn"
write_pgn '1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6 4. O-O *' "$tmp/castle_spaced.pgn"
write_pgn '1.e4 e5 2.Nf3 {c} 2...Nc6 3.Bc4 Nf6 4.O-O *' "$tmp/castle_glued.pgn"
write_pgn '1 . e4 e5 2 . Nf3 Nc6 *' "$tmp/spaced_dots.pgn"
write_pgn '1 .e4 e5 2 .Nf3 2 ...Nc6 *' "$tmp/spaced_glued.pgn"
write_pgn '1. e4 1. ... e5 *' "$tmp/spaced_black.pgn"
write_pgn '1.e4 e5 2.Qxf7 *' "$tmp/glued_illegal.pgn"
write_pgn '1. e4 e5 2. O-O Nc6 *' "$tmp/illegal_castle.pgn"
printf '[Event "fixture"]\n[FEN "2k5/8/8/8/4Q2Q/8/8/K6Q w - - 0 1"]\n[Result "*"]\n\n%s\n' \
  '1. Qh4e1 *' > "$tmp/queens.pgn"
printf '[Event "fixture"]\n[FEN "2k5/8/8/8/4Q2Q/8/8/K6Q w - - 0 1"]\n[Result "*"]\n\n%s\n' \
  '1. Qe1 *' > "$tmp/queens_ambiguous.pgn"

# 1. The control.
if ! "$make_book" build "$tmp/control.pgn" --out "$tmp/control.bin" \
    > "$tmp/control.out" 2>&1; then
  fail "control: build exited non-zero: $(cat "$tmp/control.out")"
fi
grep -q 'games cut short      0' "$tmp/control.out" \
  || fail "control: expected 0 games cut short: $(cat "$tmp/control.out")"
grep -q 'entries written      4' "$tmp/control.out" \
  || fail "control: expected 4 entries: $(cat "$tmp/control.out")"

# 2. Annotated, byte-identical to the control.
if ! "$make_book" build "$tmp/annotated.pgn" --out "$tmp/annotated.bin" \
    > "$tmp/annotated.out" 2>&1; then
  fail "annotated: build exited non-zero: $(cat "$tmp/annotated.out")"
fi
grep -q 'games cut short      0' "$tmp/annotated.out" \
  || fail "annotated: the annotation cut the game short: $(cat "$tmp/annotated.out")"
if [[ -f "$tmp/control.bin" && -f "$tmp/annotated.bin" ]]; then
  cmp -s "$tmp/control.bin" "$tmp/annotated.bin" \
    || fail "annotated: book differs from the control's"
fi

# 3. An unparseable token refuses the build.
"$make_book" build "$tmp/illegal.pgn" --out "$tmp/illegal.bin" \
  > "$tmp/illegal.out" 2>&1
status=$?
[[ $status -ne 0 ]] || fail "illegal: build exited 0"
[[ ! -e "$tmp/illegal.bin" ]] || fail "illegal: a book was written at --out"
grep -q 'Qxf7' "$tmp/illegal.out" \
  || fail "illegal: the report does not name the token: $(cat "$tmp/illegal.out")"

# 4. --allow-cut-short: the game is dropped from the bad token on.
if ! "$make_book" build "$tmp/illegal.pgn" --out "$tmp/allowed.bin" \
    --allow-cut-short > "$tmp/allowed.out" 2>&1; then
  fail "allow-cut-short: build exited non-zero: $(cat "$tmp/allowed.out")"
fi
grep -q 'games cut short      1' "$tmp/allowed.out" \
  || fail "allow-cut-short: expected 1 game cut short: $(cat "$tmp/allowed.out")"
grep -q 'entries written      2' "$tmp/allowed.out" \
  || fail "allow-cut-short: expected the 2 entries before the bad token: $(cat "$tmp/allowed.out")"
[[ -f "$tmp/allowed.bin" ]] || fail "allow-cut-short: no book written"

# 7. Import-format move numbers: glued builds byte-identically to the control.
if ! "$make_book" build "$tmp/glued.pgn" --out "$tmp/glued.bin" \
    > "$tmp/glued.out" 2>&1; then
  fail "glued: build exited non-zero: $(cat "$tmp/glued.out")"
fi
grep -q 'games cut short      0' "$tmp/glued.out" \
  || fail "glued: the glued move number cut the game short: $(cat "$tmp/glued.out")"
grep -q 'entries written      4' "$tmp/glued.out" \
  || fail "glued: expected 4 entries: $(cat "$tmp/glued.out")"
# Unlike property 2, a missing book is a failure here and not a skipped check.
{ [[ -f "$tmp/control.bin" ]] && [[ -f "$tmp/glued.bin" ]] \
  && cmp -s "$tmp/control.bin" "$tmp/glued.bin"; } \
  || fail "glued: book differs from the control's"

# 8. A black indication after a comment, and castling glued to its number.
if ! "$make_book" build "$tmp/castle_spaced.pgn" --out "$tmp/castle_spaced.bin" \
    > "$tmp/castle_spaced.out" 2>&1; then
  fail "castle_spaced: build exited non-zero: $(cat "$tmp/castle_spaced.out")"
fi
grep -q 'entries written      7' "$tmp/castle_spaced.out" \
  || fail "castle_spaced: expected 7 entries: $(cat "$tmp/castle_spaced.out")"
if ! "$make_book" build "$tmp/castle_glued.pgn" --out "$tmp/castle_glued.bin" \
    > "$tmp/castle_glued.out" 2>&1; then
  fail "castle_glued: build exited non-zero: $(cat "$tmp/castle_glued.out")"
fi
grep -q 'games cut short      0' "$tmp/castle_glued.out" \
  || fail "castle_glued: the game was cut short: $(cat "$tmp/castle_glued.out")"
grep -q 'entries written      7' "$tmp/castle_glued.out" \
  || fail "castle_glued: expected 7 entries: $(cat "$tmp/castle_glued.out")"
{ [[ -f "$tmp/castle_spaced.bin" ]] && [[ -f "$tmp/castle_glued.bin" ]] \
  && cmp -s "$tmp/castle_spaced.bin" "$tmp/castle_glued.bin"; } \
  || fail "castle_glued: book differs from the spaced twin's"

# 9. A failed write leaves a pre-existing destination byte-identical and no
#    temporary beside it. `ulimit -f 0` fails the first write with EFBIG -- the
#    tool ignores SIGXFSZ, so the limit arrives as an error and not as a kill --
#    and RLIMIT_FSIZE is per process, so the subshell scopes it. The output goes
#    through a pipe: a redirection to a file would hit the same limit.
printf 'previous book' > "$tmp/keep.bin"
cp "$tmp/keep.bin" "$tmp/keep.before"
out=$( ( ulimit -f 0; "$make_book" build "$tmp/control.pgn" --out "$tmp/keep.bin" ) 2>&1 )
status=$?
[[ $status -ne 0 ]] || fail "atomic: build exited 0 under a zero file-size limit"
cmp -s "$tmp/keep.bin" "$tmp/keep.before" \
  || fail "atomic: the destination changed: $(wc -c < "$tmp/keep.bin") bytes"
[[ ! -e "$tmp/keep.bin.tmp" ]] || fail "atomic: temporary left beside the destination"
grep -q 'book not written' <<< "$out" || fail "atomic: no refusal message: $out"

# 10. Success replaces a pre-existing destination and leaves no temporary.
printf 'previous book' > "$tmp/replace.bin"
"$make_book" build "$tmp/control.pgn" --out "$tmp/replace.bin" \
  > "$tmp/replace.out" 2>&1 \
  || fail "replace: build exited non-zero: $(cat "$tmp/replace.out")"
{ [[ -f "$tmp/control.bin" ]] && cmp -s "$tmp/replace.bin" "$tmp/control.bin"; } \
  || fail "replace: the destination is not the control book"
[[ ! -e "$tmp/replace.bin.tmp" ]] || fail "replace: temporary left beside the destination"

# 11. The cut-short refusal still precedes any write, so a pre-existing
#     destination survives it untouched -- the temporary is never created.
printf 'previous book' > "$tmp/refused.bin"
"$make_book" build "$tmp/illegal.pgn" --out "$tmp/refused.bin" > /dev/null 2>&1
[[ "$(cat "$tmp/refused.bin")" == "previous book" ]] \
  || fail "refused: the destination changed"
[[ ! -e "$tmp/refused.bin.tmp" ]] || fail "refused: a temporary was created"

# 12. White space between the digits and the dots, PGN 8.2.2.1. The dots reach
#     the splitter as their own token: alone they are dropped, and a move glued
#     behind them is split off it exactly as `1.e4` is.
for form in spaced_dots spaced_glued; do
  if ! "$make_book" build "$tmp/$form.pgn" --out "$tmp/$form.bin" \
      > "$tmp/$form.out" 2>&1; then
    fail "$form: build exited non-zero: $(cat "$tmp/$form.out")"
  fi
  grep -q 'games cut short      0' "$tmp/$form.out" \
    || fail "$form: the whitespace form cut the game short: $(cat "$tmp/$form.out")"
  grep -q 'entries written      4' "$tmp/$form.out" \
    || fail "$form: expected 4 entries: $(cat "$tmp/$form.out")"
  { [[ -f "$tmp/control.bin" ]] && [[ -f "$tmp/$form.bin" ]] \
    && cmp -s "$tmp/control.bin" "$tmp/$form.bin"; } \
    || fail "$form: book differs from the control's"
done
# A black indication spaced away from its own dots, mid-game: `1. ... e5`.
if ! "$make_book" build "$tmp/spaced_black.pgn" --out "$tmp/spaced_black.bin" \
    > "$tmp/spaced_black.out" 2>&1; then
  fail "spaced_black: build exited non-zero: $(cat "$tmp/spaced_black.out")"
fi
grep -q 'games cut short      0' "$tmp/spaced_black.out" \
  || fail "spaced_black: the game was cut short: $(cat "$tmp/spaced_black.out")"
grep -q 'entries written      2' "$tmp/spaced_black.out" \
  || fail "spaced_black: expected 2 entries: $(cat "$tmp/spaced_black.out")"

# 13. The message quotes the token as written. `2.Qxf7` names the one line that
#     holds it; `Qxf7` names every line that plays the move somewhere.
"$make_book" build "$tmp/glued_illegal.pgn" --out "$tmp/glued_illegal.bin" \
  > "$tmp/glued_illegal.out" 2>&1
status=$?
[[ $status -ne 0 ]] || fail "glued_illegal: build exited 0"
grep -q "cannot parse '2.Qxf7' at ply 2" "$tmp/glued_illegal.out" \
  || fail "glued_illegal: the report does not quote the token as written: $(cat "$tmp/glued_illegal.out")"
# Without this the property passes on a substring of the bare form.
grep -q "cannot parse 'Qxf7'" "$tmp/glued_illegal.out" \
  && fail "glued_illegal: the report still quotes the bare move: $(cat "$tmp/glued_illegal.out")"

# 14. Castling the position does not allow, through both tools.
"$make_book" build "$tmp/illegal_castle.pgn" --out "$tmp/illegal_castle.bin" \
  > "$tmp/illegal_castle.out" 2>&1
status=$?
[[ $status -ne 0 ]] || fail "illegal_castle: build exited 0"
[[ ! -e "$tmp/illegal_castle.bin" ]] || fail "illegal_castle: a book was written at --out"
grep -q "cannot parse 'O-O' at ply 2: no legal move matches it" "$tmp/illegal_castle.out" \
  || fail "illegal_castle: the report does not name the token and the reason: $(cat "$tmp/illegal_castle.out")"
printf 'O-O\n' | "$pgn_to_positions" > "$tmp/p_castle.tsv" 2> "$tmp/p_castle.err"
status=$?
[[ $status -ne 0 ]] || fail "positions castle: exited 0"
[[ ! -s "$tmp/p_castle.tsv" ]] || fail "positions castle: printed a position: $(cat "$tmp/p_castle.tsv")"
grep -q "could not parse 'O-O' at ply 0: no legal move matches it" "$tmp/p_castle.err" \
  || fail "positions castle: stderr does not name the token and the reason: $(cat "$tmp/p_castle.err")"

# 15. File and rank together name the queen; the bare destination names three.
if ! "$make_book" build "$tmp/queens.pgn" --out "$tmp/queens.bin" \
    > "$tmp/queens.out" 2>&1; then
  fail "queens: build exited non-zero: $(cat "$tmp/queens.out")"
fi
grep -q 'entries written      1' "$tmp/queens.out" \
  || fail "queens: expected 1 entry: $(cat "$tmp/queens.out")"
"$make_book" dump "$tmp/queens.bin" --top 1 > "$tmp/queens.dump" 2>&1
grep -q ' h4e1 ' "$tmp/queens.dump" \
  || fail "queens: the entry is not h4e1: $(cat "$tmp/queens.dump")"
"$make_book" build "$tmp/queens_ambiguous.pgn" --out "$tmp/queens_ambiguous.bin" \
  > "$tmp/queens_ambiguous.out" 2>&1
status=$?
[[ $status -ne 0 ]] || fail "queens_ambiguous: build exited 0"
grep -q "cannot parse 'Qe1' at ply 0: more than one legal move matches it" "$tmp/queens_ambiguous.out" \
  || fail "queens_ambiguous: the report does not say why: $(cat "$tmp/queens_ambiguous.out")"

# 5. pgn_to_positions, annotated against clean.
printf 'e4 e5 Nf3 Nc6\n' | "$pgn_to_positions" > "$tmp/p_control.tsv" \
  || fail "positions control: exited non-zero"
printf 'e4!? e5 Nf3 Nc6\n' | "$pgn_to_positions" > "$tmp/p_annotated.tsv" \
  || fail "positions annotated: exited non-zero"
# The second column echoes the token as given, `e4!?` against `e4`, so the
# comparison is over everything but it: ply, long algebraic, FEN and phase.
cmp -s <(cut -f1,3- "$tmp/p_control.tsv") <(cut -f1,3- "$tmp/p_annotated.tsv") \
  || fail "positions annotated: positions differ from the clean line's"
expected_first="0	e4	e2e4	rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
first="$(head -n 1 "$tmp/p_control.tsv" | cut -f1-4)"
[[ "$first" == "$expected_first" ]] \
  || fail "positions control: first line is '$first'"
# Four moves and the position after the last one: five lines.
[[ "$(wc -l < "$tmp/p_control.tsv" | tr -d ' ')" == "5" ]] \
  || fail "positions control: expected 5 lines"

# 6. pgn_to_positions on an unparseable token.
printf 'e4 e5 Qxf7\n' | "$pgn_to_positions" > "$tmp/p_illegal.tsv" 2> "$tmp/p_illegal.err"
status=$?
[[ $status -ne 0 ]] || fail "positions illegal: exited 0"

# 16. The whole third column of four games, so a letter missing, in the wrong
#     case, or printed on a move that is no promotion all fail. The games are
#     constructions that reach a promotion in a few moves; each expected column
#     is python-chess 1.11.2's `Move.uci()` for every move of the line, the
#     moves parsed by its `Board.parse_san` from the start position, then the
#     final row's `-`.
lan_column()
{
  local name="$1" moves="$2" want="$3" got
  if ! printf '%s\n' "$moves" | "$pgn_to_positions" > "$tmp/p_$name.tsv" 2> "$tmp/p_$name.err"; then
    fail "lan $name: exited non-zero: $(cat "$tmp/p_$name.err")"
    return
  fi
  got="$(cut -f3 "$tmp/p_$name.tsv" | paste -sd' ' -)"
  [[ "$got" == "$want" ]] || fail "lan $name: third column is '$got', expected '$want'"
}
lan_column queen 'b4 a5 bxa5 Ra6 h3 Rb6 a6 Rb5 a7 Rb4 a8=Q' \
  'b2b4 a7a5 b4a5 a8a6 h2h3 a6b6 a5a6 b6b5 a6a7 b5b4 a7a8q -'
lan_column knight 'b4 a5 bxa5 Ra6 h3 Rb6 a6 Rb5 a7 Rb4 a8=N' \
  'b2b4 a7a5 b4a5 a8a6 h2h3 a6b6 a5a6 b6b5 a6a7 b5b4 a7a8n -'
lan_column capture 'b4 a5 bxa5 Ra6 h3 Rb6 a6 Rb5 a7 Rb4 axb8=R' \
  'b2b4 a7a5 b4a5 a8a6 h2h3 a6b6 a5a6 b6b5 a6a7 b5b4 a7b8r -'
lan_column black 'a4 b5 h3 bxa4 h4 a3 h5 axb2 h6 bxc1=N' \
  'a2a4 b7b5 h2h3 b5a4 h3h4 a4a3 h4h5 a3b2 h5h6 b2c1n -'

if [[ $failures -ne 0 ]]; then
  echo "$failures failure(s)" >&2
  exit 1
fi

echo "ok"
