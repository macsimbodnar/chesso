#!/usr/bin/env bash
#
# S369: conversion with and without mop-up, read by S124's P1 instrument as S124 ran it --
# the same starts, the same budget, no adjudication -- so the counts sit beside P1's 759 and
# 862 of 984 (adocs/plan_done/S124_endgame_scaling_factors.md, "P1's reading").
#
#   cd <WORKTREE> && nohup setsid -w adocs/data/S369_conversion.sh HEAD_CHESSO CAND_CHESSO OUT \
#       > OUT.log 2>&1 & echo $!
#
# HEAD_CHESSO is 97d86ff's engine (mop-up at zero, bench 4707943), CAND_CHESSO the S369 tree's
# (mop-up at P1's weights, bench 4586026); both are benched here first and the run refuses
# any other count. OUT is a fresh directory.
#
# The instrument is adocs/data/S124_p0.py `play`, unchanged: two processes a start, one a
# side, Hash 16, Threads 1, `ucinewgame` at the start, `go nodes 100000` a move, the whole
# move list sent each time; the game ends under the laws or at 100 plies, and converted is
# mate of the bare king inside them. The starts are P1's, read from its own records
# (adocs/data/S124_p1_head_fresh.tsv, 984 fresh starts of five classes, and
# S124_p1_head_kbb.tsv, KBBvK's 126 training starts); `play` reads their first seven
# columns, the start, and none of P1's outcomes.
#
# What it prints, deciding nothing: S124_p0.py `read` for each of the four records,
# `mcnemar` for each set (head against the candidate), and, start by start, whether each
# engine's games are P1's own (the move lists of adocs/data/S124_p1_head_*.tsv and
# S124_p1_cand_*.tsv): 97d86ff and P1's head, and this tree and P1's candidate, differ in
# src/ by S102's terms at zero and S340's attribute, so equal move lists say the reading
# reproduces P1's and unequal ones say where it does not.
#
# Cost, measured by P1 at 12 workers: head 144 s and the candidate 85 s on the fresh
# starts, 23 s and 12 s on KBBvK's: about 4.4 min of the whole machine, 11 workers here.
# Ends S369-CONVERSION-DONE or S369-CONVERSION-FAILED, the last line either way.

set -uo pipefail

fail()
{
  echo "S369-CONVERSION-FAILED: $*"
  exit 1
}

[[ $# -eq 3 ]] || fail "usage: $0 HEAD_CHESSO CAND_CHESSO OUT"
head_bin="$1"
cand_bin="$2"
out="$3"
py="${PY:-$HOME/.venv/chess/bin/python}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

[[ -x "$head_bin" && -x "$cand_bin" ]] || fail "an engine is missing or not executable"
[[ ! -e "$out" ]] || fail "$out exists; name a fresh directory"
mkdir -p "$out" || fail "cannot make $out"

bench_of()
{
  "$1" bench 2> /dev/null | awk '/ nodes .* nps/ {print $1}' | tail -n 1
}
[[ "$(bench_of "$head_bin")" == 4707943 ]] || fail "$head_bin does not bench 4707943"
[[ "$(bench_of "$cand_bin")" == 4586026 ]] || fail "$cand_bin does not bench 4586026"
echo "head      $head_bin sha256 $(sha256sum "$head_bin" | cut -d' ' -f1), bench 4707943"
echo "candidate $cand_bin sha256 $(sha256sum "$cand_bin" | cut -d' ' -f1), bench 4586026"

for set in fresh kbb; do
  for side in head cand; do
    bin="$head_bin"
    [[ "$side" == cand ]] && bin="$cand_bin"
    "$py" "$here/S124_p0.py" play --starts "$here/S124_p1_head_$set.tsv" --engine "$bin" \
        --out "$out/${side}_$set.tsv" --nodes 100000 --workers 11 ||
      fail "play $side $set"
  done
done

for set in fresh kbb; do
  for side in head cand; do
    echo "== $side, $set"
    "$py" "$here/S124_p0.py" read "$out/${side}_$set.tsv" || fail "read $side $set"
  done
  echo "== mcnemar, $set"
  "$py" "$here/S124_p0.py" mcnemar "$out/head_$set.tsv" "$out/cand_$set.tsv" || fail "mcnemar $set"
done

"$py" - "$here" "$out" << 'EOF' || fail "the identity reading"
import sys
here, out = sys.argv[1], sys.argv[2]
def records(path):
    rows = {}
    for line in open(path):
        if line.startswith("#") or line.startswith("id\t"):
            continue
        f = line.rstrip("\n").split("\t")
        rows[f[0]] = (f[7], f[10] if len(f) > 10 else "")
    return rows
for s in ("fresh", "kbb"):
    for side, p1 in (("head", "head"), ("cand", "cand")):
        mine = records("%s/%s_%s.tsv" % (out, side, s))
        theirs = records("%s/S124_p1_%s_%s.tsv" % (here, p1, s))
        same = sum(1 for k in mine if k in theirs and mine[k] == theirs[k])
        moved = sorted(k for k in mine if k in theirs and mine[k] != theirs[k])
        print("identity %-4s %-5s: %d of %d starts play P1's own game%s" % (
            side, s, same, len(mine),
            "" if not moved else "; differ: " + " ".join(moved[:20])))
EOF

echo "S369-CONVERSION-DONE"
