#!/usr/bin/env bash
# S352 accept (5): a corpus generated after S352 differs from one generated before it only in
# the games that ended on a mate with the halfmove clock at 100, and datagen's seed-to-games
# mapping is otherwise unchanged. Two runs with the same arguments and seed, one by the
# datagen before S352 and one by S352's, compared by adocs/data/S352_compare.py.
#
#   BEFORE=<datagen> AFTER=<datagen> adocs/data/S352_compare.sh small|corpus
#
# BEFORE is the parent's datagen, built from 81db9a3's tools/datagen.cpp and
# tools/datagen_rules.hpp; AFTER is S352's. STAGE:
#
#   small   GAMES (2400) games at 2000 nodes a move, seed 2027352000, adjudication off
#           (--resign-plies 100000). Off so that a won game is played to its end, mate or
#           clock, which is where a mate on the hundredth halfmove happens: at the corpus's
#           settings one side holding 2000 for 6 plies ends most won games first, and a run
#           small enough to be quick would likely hold none of the games the fix changes.
#   corpus  120 games at S122's corpus settings, 100000 nodes a move, adjudication on, seed
#           2027352100: the mapping unchanged where the corpora are played.
#
# Both stages: `--leaf root,qs --quiet-limit 30000 --threads 12 --games-out games.tsv`, each
# run in its own directory, OUT/before and OUT/after, OUT defaulting to .tuning/s352/<stage>,
# run from there so the files' names in the two logs are the same. The two seeds' ranges,
# [seed, seed + GAMES) and the worker seeds [seed, seed + 12), meet none of the runs
# S122's corpus log lists (adocs/data/S122_generate.sh's check, .tuning/s122/corpus/
# generate.log); the nearest is S122's top-up, [2026800349, 2026950349).
#
# Then: S352_compare.py over the two runs; S352_count.py over the before run's root leaf and
# games file, writing OUT/bound_ids.tsv, the games its records cannot clear; and the compare
# again with that bound, every changed game having to be in it. PY (~/.venv/chess/bin/python)
# runs S352_count.py, which needs python-chess; DEPTH (3) is its --depth. A changed game the
# count finds a mating line for has to carry that mate's result.
#
# Machine time on the workstation, estimated from S122's corpus, 150000 games in 19 h 57 m at
# 100000 nodes a move (about 7500 an hour, its generate.log's started and ended lines), and
# S331's 2400 games in 1160 s at the same settings: corpus about a minute a run; small, at a
# fiftieth of the nodes a move and games perhaps twice as long without adjudication, about a
# minute a run at 2400 games and five at 12000. Ceiling for a watcher: 30 minutes either
# stage. An OUT that exists is refused and never written over. Its last line is
# S352-COMPARE-<STAGE>-DONE or -FAILED.
set -uo pipefail

# One brace group, read whole before any of it runs: an edit to this file mid-run does not
# reach the run (S331_measure.sh's first run).
{

root="$(git rev-parse --show-toplevel)"
STAGE="${1:-}"
PY="${PY:-$HOME/.venv/chess/bin/python}"
DEPTH="${DEPTH:-3}"

case "$STAGE" in
  small)
    GAMES="${GAMES:-2400}" NODES=2000 SEED=2027352000
    EXTRA=(--resign-plies 100000) ;;
  corpus)
    GAMES=120 NODES=100000 SEED=2027352100
    EXTRA=() ;;
  *)
    echo "usage: BEFORE=<datagen> AFTER=<datagen> $0 small|corpus"; exit 2 ;;
esac

marker="S352-COMPARE-${STAGE^^}"
OUT="${OUT:-$root/.tuning/s352/$STAGE}"
finished=0
trap '(( finished )) || echo "$marker-FAILED"' EXIT
fail() { echo "$*"; exit 1; }

[[ -x "${BEFORE:-}" && -x "${AFTER:-}" ]] || fail "refused: BEFORE and AFTER must name two datagen binaries"
# Each run is started from its own directory, so a path relative to the caller's has to be
# made absolute here or it names nothing there.
BEFORE="$(realpath "$BEFORE")"
AFTER="$(realpath "$AFTER")"
[[ ! -e "$OUT" ]] || fail "refused: $OUT exists; a run is never written over"
"$PY" -c 'import chess' 2> /dev/null || fail "refused: $PY has no python-chess"

ARGS=(--leaf root,qs --games "$GAMES" --nodes "$NODES" --threads 12 --seed "$SEED"
      --quiet-limit 30000 "${EXTRA[@]}")

echo "S352 compare, $STAGE, $(date -Iseconds)"
echo "before    sha256 $(sha256sum "$BEFORE" | cut -d' ' -f1)  $BEFORE"
echo "after     sha256 $(sha256sum "$AFTER" | cut -d' ' -f1)  $AFTER"
echo "command   datagen --out pool.tsv ${ARGS[*]} --games-out games.tsv"

for side in before after; do
  bin="$BEFORE"
  [[ "$side" == after ]] && bin="$AFTER"
  mkdir -p "$OUT/$side" || fail "cannot make $OUT/$side"
  start=$(date +%s)
  (cd "$OUT/$side" && "$bin" --out pool.tsv "${ARGS[@]}" --games-out games.tsv 2> generate.log) ||
    fail "$side: datagen exited $?; $OUT/$side/generate.log"
  echo "$side    $(( $(date +%s) - start )) s, exit 0"
  grep -E '^repetition:' "$OUT/$side/generate.log" | sed 's/^/  /'
done

python3 "$root/adocs/data/S352_compare.py" "$OUT/before" "$OUT/after" ||
  fail "the compare failed"

"$PY" -B "$root/adocs/data/S352_count.py" --root "$OUT/before/pool.tsv.root" \
  --games "$OUT/before/games.tsv" --depth "$DEPTH" --ids "$OUT/bound_ids.tsv" > "$OUT/count.txt" ||
  fail "S352_count.py failed; $OUT/count.txt"
sed 's/^/  /' "$OUT/count.txt"

python3 "$root/adocs/data/S352_compare.py" "$OUT/before" "$OUT/after" "$OUT/bound_ids.tsv" |
  tail -n 2 || fail "the compare with the bound failed"

finished=1
echo "$marker-DONE"
exit 0
}
