#!/usr/bin/env python3
"""S383's accept (1): a planted QUEEN that every static_assert admits drives evaluate() past int16.

    S383_plant.py accept1 --tree TREE --ref REF --out DIR [--cxx CXX] [--jobs N]

For each plant (QUEEN 2300, the step file's, and QUEEN 3500, past MATE_MIN) and each source
(REF's src/, `git archive`, and TREE's src/ as it stands), copies src/ into DIR, sets the one
`#define QUEEN` line there, and builds a probe twice -- with asserts and with -DNDEBUG -- from
the probe below and the engine's bitboard, evaluation, utils, transposition_table and
search_params units, as the step file's reproduction did (the link flag stands in for the units
the probe never calls). The probe loads the step file's counting construction, fifteen white
queens around a black king, Black to move, and prints evaluate(), evaluate_cheap(), both lazy
shortcuts and what tt_eval_to_store() keeps of evaluate(), one line each, flushed before the
store so an assertion there leaves the lines above it.

Expected, and checked; exit 1 on any miss, and a plant the compiler refuses is a miss:
  REF   compiles; |evaluate()| > INT16_MAX (and > MATE_MIN for 3500); the assert build aborts
        in tt_eval_to_store with exit 134; the NDEBUG build stores -32767, not evaluate().
  TREE  compiles; both builds exit 0; |evaluate()| <= INT16_MAX, evaluate_cheap() is
        -(INT16_MAX - LAZY_EVAL_MARGIN), the lazy shortcuts inside int16, and the store keeps
        evaluate() whole.
Prints one line per build and `accept1: pass` or `accept1: MISS ...` last.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

INT16_MAX = 32767
MATE_MIN = 48000
PLANTS = (2300, 3500)
UNITS = ("bitboard.cpp", "evaluation.cpp", "utils.cpp", "transposition_table.cpp",
         "search_params.cpp")
FEN = "8/1QQQQQ2/1Q3Q2/1Q1k1Q2/1Q3Q2/1QQQQ3/8/7K b - - 0 1"
PROBE = r"""#include <cstdio>
#include "bitboard.hpp"
#include "evaluation.hpp"
#include "search_params.hpp"
#include "transposition_table.hpp"
static game_t game;
int main() {
  initialize_game_const_data(&game);
  if (!load_FEN("%s", &game)) { std::puts("refused"); return 1; }
  const int eval = evaluate(&game.board);
  const int cheap = evaluate_cheap(&game.board);
  bool exact = false;
  const int beta = cheap - LAZY_EVAL_MARGIN;
  const int alpha = cheap + LAZY_EVAL_MARGIN;
  std::printf("margin %%d\n", LAZY_EVAL_MARGIN);
  std::printf("evaluate %%d\n", eval);
  std::printf("cheap %%d\n", cheap);
  std::printf("lazy_beta %%d\n", evaluate_lazy(&game.board, beta - 1, beta, &exact));
  std::printf("lazy_alpha %%d\n", evaluate_lazy(&game.board, alpha, alpha + 1, &exact));
  std::fflush(stdout);
  tt_entry_t entry{};
  std::printf("stored %%d\n", tt_eval_to_store(&entry, game.board.hash, eval));
  return 0;
}
""" % FEN


def plant_source(tree, ref, queen, where):
    """DIR/src: REF's (git archive) or TREE's working src/, with QUEEN set to `queen`."""
    if os.path.exists(where):
        shutil.rmtree(where)
    os.makedirs(where)
    if ref:
        archive = subprocess.run(["git", "-C", tree, "archive", ref, "src"], check=True,
                                 capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", where], input=archive, check=True)
    else:
        shutil.copytree(os.path.join(tree, "src"), os.path.join(where, "src"))
    path = os.path.join(where, "src", "eval_tables.hpp")
    text = open(path).read()
    pattern = re.compile(r"^#define QUEEN +\d+$", re.M)
    if len(pattern.findall(text)) != 1:
        raise SystemExit(f"{path}: not exactly one `#define QUEEN <n>` line")
    open(path, "w").write(pattern.sub(f"#define QUEEN  {queen}", text))
    with open(os.path.join(where, "probe.cpp"), "w") as handle:
        handle.write(PROBE)


def build_and_run(cxx, where, ndebug):
    """(compiled, exit code, {name: value}, the run's whole output)."""
    exe = os.path.join(where, "probe_release" if ndebug else "probe_assert")
    cmd = [cxx, "-std=c++20", "-O1", "-w", "-Isrc"] + (["-DNDEBUG"] if ndebug else [])
    cmd += ["probe.cpp"] + [os.path.join("src", u) for u in UNITS]
    cmd += ["-o", exe, "-Wl,--unresolved-symbols=ignore-all"]
    built = subprocess.run(cmd, cwd=where, capture_output=True, text=True)
    if built.returncode != 0:
        first = next((line for line in built.stderr.splitlines() if "error" in line), "")
        return False, built.returncode, {}, first
    ran = subprocess.run([exe], cwd=where, capture_output=True, text=True, timeout=120)
    # A process killed by a signal reads -N here; the shell's 128 + N is what the step names.
    code = ran.returncode if ran.returncode >= 0 else 128 - ran.returncode
    values = {}
    for line in ran.stdout.splitlines():
        fields = line.split()
        if len(fields) == 2 and re.fullmatch(r"-?\d+", fields[1]):
            values[fields[0]] = int(fields[1])
    return True, code, values, ran.stdout + ran.stderr


def judge(side, queen, ndebug, result):
    """The misses of one build against the expectations in the docstring."""
    compiled, code, v, output = result
    if not compiled:
        return [f"the compiler refuses the plant: {output}"]
    miss = []
    e = v.get("evaluate")
    if e is None:
        return [f"no evaluate line (exit {code})"]
    if side == "ref":
        if abs(e) <= INT16_MAX:
            miss.append(f"|evaluate()| {abs(e)} is not past INT16_MAX")
        if queen == 3500 and abs(e) <= MATE_MIN:
            miss.append(f"|evaluate()| {abs(e)} is not past MATE_MIN")
        if ndebug:
            if code != 0 or v.get("stored") != -INT16_MAX:
                miss.append(f"release: exit {code}, stored {v.get('stored')}, not -32767")
        elif code != 134 or "tt_eval_to_store" not in output or "Assertion" not in output:
            miss.append(f"assert build: exit {code}, not 134 at tt_eval_to_store's assertion")
    else:
        limit = INT16_MAX - v.get("margin", 0)
        if code != 0:
            miss.append(f"exit {code}")
        if abs(e) > INT16_MAX:
            miss.append(f"|evaluate()| {abs(e)} past INT16_MAX")
        if v.get("cheap") != -limit:
            miss.append(f"evaluate_cheap() {v.get('cheap')}, not {-limit}")
        for name in ("lazy_beta", "lazy_alpha"):
            if name not in v or abs(v[name]) > INT16_MAX:
                miss.append(f"{name} {v.get(name)} past INT16_MAX")
        if v.get("stored") != e:
            miss.append(f"stored {v.get('stored')}, not evaluate()'s {e}")
    return miss


def accept1(args):
    os.makedirs(args.out, exist_ok=True)
    jobs = []
    for queen in PLANTS:
        for side, ref in (("ref", args.ref), ("tree", None)):
            where = os.path.join(args.out, f"{side}_queen{queen}")
            plant_source(args.tree, ref, queen, where)
            for ndebug in (False, True):
                jobs.append((side, queen, ndebug, where))
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(lambda j: build_and_run(args.cxx, j[3], j[2]), jobs))
    misses = []
    for (side, queen, ndebug, _where), result in zip(jobs, results):
        compiled, code, v, _output = result
        label = f"{side:4} {args.ref if side == 'ref' else 'tree':8} QUEEN {queen} " \
                f"{'NDEBUG' if ndebug else 'assert'}"
        shown = " ".join(f"{k} {v[k]}" for k in ("margin", "evaluate", "cheap", "lazy_beta",
                                                  "lazy_alpha", "stored") if k in v)
        miss = judge(side, queen, ndebug, result)
        print(f"{label}: built {'yes' if compiled else 'no'}, exit {code}; {shown}"
              + (f"; MISS: {'; '.join(miss)}" if miss else "; as expected"))
        misses += [f"{label}: {m}" for m in miss]
    print("accept1: " + ("pass" if not misses else "MISS " + " | ".join(misses)))
    return 1 if misses else 0


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="mode", required=True)
    a = sub.add_parser("accept1")
    a.add_argument("--tree", required=True)
    a.add_argument("--ref", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--cxx", default="g++")
    a.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    args = p.parse_args(argv)
    return accept1(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
