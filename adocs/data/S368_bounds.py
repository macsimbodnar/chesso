#!/usr/bin/env python3
"""S368: the compile-time overflow proofs read another way, and the compiler asked for its own.

    S368_bounds.py enumerate HEADER... --tree TREE [--worktree] [--mopup-from-tree]
    S368_bounds.py compiler HEADER... --tree TREE [--ref REF] [--mopup-from-tree] [--cxx CXX] [-D NAME]...
    S368_bounds.py plants --tree TREE --out DIR [--worktree]
    S368_bounds.py accept3 --tree TREE --ref REF --plants DIR [--cxx CXX]
    S368_bounds.py --self-test

The four bounds S368 tightened -- src/eval_tables.hpp psqt_bound and src/evaluation.cpp
stage_one_bound, stage_one_with_mopup and mobility_bound -- are closed forms the compiler
evaluates. adocs/data/S126_refit.py `bounds` repeats those forms term by term. This script
computes the same four numbers from a model of what is added, written below from the
engine's code: who adds (a side's men, at most fifteen beside the king, or one side
only), how many adds, and which values each add can take. Each group's largest and
smallest add by one side, over every subset of its adds, is found by a dynamic programme
over the men (over the squares for the piece-square tables), never by the closed form;
a group's reach is then White's largest less Black's smallest, Black's adds being
subtracted. The two readings agreeing on a vector says the closed form is the exact
maximum of the stated model; the compiler agreeing with both says the source computes
it. The model itself is the argument the source states beside each assert.

HEADER is a tuner-emitted header, or `HEAD` for the tree's own constants. The tree's
constants fill every array a header does not emit. --mopup-from-tree keeps the tree's
mop-up weights whatever the header says, for a header from a tuner older than b5948dd,
which carries mop-up at 0 (DEC-387).

ENUMERATE prints, per header, each bound by this model beside S126_refit.py's closed form
and the form before S368, and exits 1 on any disagreement between the two readings.

COMPILER copies TREE's src/ as it stands (or REF's, `git archive`, with --ref) into a
scratch directory, applies the header there (this script's applier: each emitted array,
table, define and scalar matched by name exactly once, its width unchanged), and compiles
src/evaluation.cpp -fsyntax-only with a probe that names each bound the source declares
in a diagnostic (s368_<name><VALUE>), and the static_asserts that fail, by their
messages. It prints the compiler's value beside both readings and exits 1 unless the
three agree (a source before S368 declares stage_one_bound and stage_one_with_mopup only;
those are checked against the form before S368). Each compile takes about a second.

PLANTS writes S368's accept (3) headers from TREE's constants, each one array changed:
for psqt_bound, stage_one_bound, stage_one_with_mopup and mobility_bound, a header
`<bound>_between.hpp` whose bound the form before S368 refuses while every bound S368
proves holds, and `<bound>_past.hpp` whose S368 bound itself is over 32767, each value
the smallest that does so, read by the closed forms; then `plants.txt`, what each is
expected to do, with its sha256. It refuses a directory that exists, and a tree whose
constants the form before S368 already refuses, naming each bound it refuses there: a
`between` plant is one array raised from the tree's constants until that form refuses,
and on such a tree it has no start (S396).

ACCEPT3 compiles, plain, TREE's constants and every plant under REF's src/ (the form
before) and TREE's working src/ (S368's), and checks accept (3): TREE's constants pass
both; each `between` plant fails its bound by name under REF and nothing under TREE;
each `past` plant fails its bound by name under TREE. Exit 1 on any miss.

--SELF-TEST (registered in tests/CMakeLists.txt as test_s368_bounds, nothing built, no
git): on the tree's own constants, and on seeded random vectors drawn around them at the
tree's keys, widths and reaches -- among them pawn-free ones, of which at least one puts a
negative mop-up beside the pieces above stage one -- the model and the closed form agree
on all four bounds and S368's form is never above the one before it; every snippet
S126_refit.py holds is in the working sources; the plants land where they say on FIXTURE
(5c695bf's constants); the applier writes the tree's own constants back unchanged; PLANTS
refuses a tree past the form before S368, on constants planted between the two forms and
past both whatever the tree's, by naming each bound that form refuses, with its value.

Standard library only, plus adocs/data/S126_refit.py (and through it S135_screen.py).
"""
import argparse
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import S126_refit as refit  # noqa: E402  (adocs/data/, by path)
from S135_screen import weights_of  # noqa: E402

HALF = 32767
HALVES = ("mg", "eg")
BOUNDS = ("psqt_fits_packed", "stage_one_bound", "stage_one_with_mopup", "mobility_threats")
# The C++ constant each bound is, since S368, and the message its static_assert carries
# (S126_refit.sh's `feasible` keys on the same messages).
CONSTANT = {"psqt_fits_packed": "psqt_bound", "stage_one_bound": "stage_one_bound",
            "stage_one_with_mopup": "stage_one_with_mopup", "mobility_threats": "mobility_bound"}
MESSAGES = (("a piece-square sum can overflow", "psqt_fits_packed"),
            ("stage one's packed sum with mop-up", "stage_one_with_mopup"),
            ("stage one's packed sum can overflow", "stage_one_bound"),
            ("a scale factor outside [0, F]", "endgame_scale_range"),
            ("the endgame factor's numerator", "endgame_factor_numerator"),
            ("mobility's packed sum", "mobility_threats"),
            ("king safety's packed sum", "king_safety_packed"),
            ("the king safety curve's x", "ks_curve_reach"))


class Refused(Exception):
    pass


# ------------------------------------------------------------------------------ the model
#
# Who adds what, read from the code (src/evaluation.cpp unless named):
#
#   MEN = 15     a side's men beside its king: load_FEN refuses a seventeenth man of a
#                colour and anything but one king of each (src/bitboard.cpp, 6a, 6b), and
#                no legal move adds a man; so at most fifteen pawns, passers, candidates,
#                pieces, or men of the other side's a threat can count
#   kings        one a side, any square of its table, or none while make_move moves it
#   psqt men     at most MEN a side, a colour's men on distinct squares in every state
#                make_move and unmake_move pass board->psqt through (captured man off
#                before the mover lands, every move off one square then on another, a
#                promotion's pawn off then the new piece on), each square read for any of
#                the five piece types' entries, the pawn's ranks 1 and 8 among them
#   passed       pawn_pass(): one bucket cell a passer off its own seventh, MEN a side
#   flats        pawn_pass(): per feature, White's count less Black's, each 0 to MEN,
#                times the weight: MEN adds of the weight a side
#   placement    add_placement_column(): White's count less Black's, each 0 to the
#                feature's reach (piece_placement_reach)
#   free, safe   passer_family_side(): one cell a passer, MEN a side
#   kings' dist. passer_family_side(): a cell times chebyshev(), 0 to 7, MEN a side
#   candidate    pawn_pass(): one cell a candidate passer, MEN a side
#   S125         pawn_pass(): one cell, or one count, a pawn, MEN a side, each array
#   outposts     add_outpost_column(): White's count less Black's, each 0 to its reach
#   space        pawn_pass() and space_pieces_term(): the same, to space_reach
#   mop-up       mopup_terms(): one side only, the side with men, its three counts, 0 to
#                6, 12 and 7, times the weights, signed for that side; and only on a
#                board without pawns (mopup_counts()), where every pawn group adds nothing
#   mobility     the stage-two loop: one cell of its type's table a knight, bishop, rook
#                or queen, MEN a side
#   threats      threat_terms(): a count of the other side's men times a cell: one cell
#                a man for every array but threat_piece and threat_king; in threat_piece
#                a rook in cells 0 and 2 and a queen in 1, 3 and 4, any of them; in
#                threat_king one cell a man in a king's zone beside the king, at most 8
MEN = 15
KINGS_DISTANCE = 7
KING_ZONE_MEN = 8
MOPUP_REACH = (6, 12, 7)
PASSER_ARRAYS = ("passed_free", "passed_safe", "candidate_passer")
DISTANCE_ARRAYS = ("passed_king_own", "passed_king_enemy")
STRUCTURE_ARRAYS = ("isolated_backward", "isolated_file", "doubled_file", "backward_rank",
                    "phalanx", "supported", "weak_unopposed")
THREAT_ONE_CELL = ("threat_pawn", "threat_minor", "hanging_piece", "hanging_pawn", "threat_push")
MOBILITY_TYPES = ("knight", "bishop", "rook", "queen")


def extremes(slots):
    """The largest and the smallest sum of one side's adds: SLOTS is a list of the values
    each add can take, any add may be absent, so every subset of the adds is covered.
    A dynamic programme over the slots, one at a time."""
    high = low = 0
    for choices in slots:
        high = max([high] + [high + c for c in choices])
        low = min([low] + [low + c for c in choices])
    return high, low


def table_extremes(table):
    """The largest and the smallest sum of at most MEN men of one colour on distinct
    squares, each square holding a man of any of the five types: a dynamic programme over
    the squares, best[k] and worst[k] the extremes with exactly k men placed so far."""
    best = [0] + [None] * MEN
    worst = [0] + [None] * MEN
    for square in range(64):
        cells = [table[t * 64 + square] for t in range(5)]
        new_best, new_worst = best[:], worst[:]
        for k in range(1, MEN + 1):
            if best[k - 1] is not None:
                value = best[k - 1] + max(cells)
                new_best[k] = value if new_best[k] is None else max(new_best[k], value)
            if worst[k - 1] is not None:
                value = worst[k - 1] + min(cells)
                new_worst[k] = value if new_worst[k] is None else min(new_worst[k], value)
        best, worst = new_best, new_worst
    return max(v for v in best if v is not None), min(v for v in worst if v is not None)


def two_sides(high_low):
    """A group both sides add to, White's adds counted and Black's subtracted: the
    difference reaches White's largest less Black's smallest, and by symmetry no further
    the other way."""
    high, low = high_low
    return high - low


def subset_sums(cells):
    """Every sum of a non-empty subset of CELLS."""
    out = []
    for mask in range(1, 1 << len(cells)):
        out.append(sum(c for i, c in enumerate(cells) if mask >> i & 1))
    return out


def groups(w, half):
    """{group: (kind, reach)} for one half; kind `pieces` (counts no pawn), `pawns`,
    `mopup`, `mobility` or `threats`."""
    out = {}
    table = w[f"psqt_{half}"]
    out["kings"] = ("pieces", two_sides(extremes([table[320:384]])))
    out["psqt men"] = ("pieces", two_sides(table_extremes(table)))
    for f, (r, v) in enumerate(zip(w["piece_placement_reach"], w[f"piece_placement_{half}"])):
        out[f"placement[{f}]"] = ("pieces", two_sides(extremes([[v]] * r)))
    for f, (r, v) in enumerate(zip(w["outpost_reach"], w[f"outpost_{half}"])):
        out[f"outpost[{f}]"] = ("pieces", two_sides(extremes([[v]] * r)))
    for f, (r, v) in enumerate(zip(w["space_reach"], w[f"space_{half}"])):
        out[f"space[{f}]"] = ("pieces", two_sides(extremes([[v]] * r)))
    out["passed"] = ("pawns", two_sides(extremes([w[f"passed_pawn_{half}"]] * MEN)))
    for f, v in enumerate(w[f"pawn_structure_{half}"]):
        out[f"flat[{f}]"] = ("pawns", two_sides(extremes([[v]] * MEN)))
    for name in PASSER_ARRAYS + STRUCTURE_ARRAYS:
        out[name] = ("pawns", two_sides(extremes([w[f"{name}_{half}"]] * MEN)))
    for name in DISTANCE_ARRAYS:
        choices = [d * c for c in w[f"{name}_{half}"] for d in range(KINGS_DISTANCE + 1)]
        out[name] = ("pawns", two_sides(extremes([choices] * MEN)))
    mopup = [[v] * r for r, v in zip(MOPUP_REACH, w[f"mopup_{half}"])]
    high, low = extremes([[v] for row in mopup for v in row])
    out["mopup"] = ("mopup", max(high, -low))
    cells = [v for t in MOBILITY_TYPES for v in w[f"mobility_{t}_{half}"]]
    out["mobility"] = ("mobility", two_sides(extremes([cells] * MEN)))
    for name in THREAT_ONE_CELL:
        out[name] = ("threats", two_sides(extremes([w[f"{name}_{half}"]] * MEN)))
    piece = w[f"threat_piece_{half}"]
    man = subset_sums([piece[0], piece[2]]) + subset_sums([piece[1], piece[3], piece[4]])
    out["threat_piece"] = ("threats", two_sides(extremes([man] * MEN)))
    out["threat_king"] = ("threats", two_sides(extremes([w[f"threat_king_{half}"]] * KING_ZONE_MEN)))
    return out


def enumerated(w):
    """The four bounds by the model: {name: value}."""
    by_half = {h: groups(w, h) for h in HALVES}

    def kind_sum(h, kinds, names=None):
        return sum(v for g, (k, v) in by_half[h].items() if k in kinds and (names is None or g in names))

    psqt = max(kind_sum(h, ("pieces",), ("kings", "psqt men")) for h in HALVES)
    stage = max(kind_sum(h, ("pieces", "pawns")) for h in HALVES)
    beside = max(kind_sum(h, ("pieces", "mopup")) for h in HALVES)
    mobility = max(kind_sum(h, ("mobility", "threats")) for h in HALVES)
    return {"psqt_fits_packed": psqt, "stage_one_bound": stage,
            "stage_one_with_mopup": max(stage, beside), "mobility_threats": mobility}


def closed(w):
    """The four bounds by S126_refit.py's closed forms, S368's: {name: value}."""
    return {n: v for n, v, *_ in refit.bounds_of(w) if n in BOUNDS}


# ------------------------------------------------------------------------- the vectors

SOURCES = ("src/eval_tables.hpp", "src/evaluation.cpp", "src/evaluation.hpp")


def tree_sources(tree, worktree):
    """TREE's working files, or its HEAD's held to S126_refit.py's snippets."""
    if worktree:
        return {p: open(os.path.join(tree, p)).read() for p in SOURCES}
    return refit.source_of(tree)


def ref_sources(tree, ref):
    """REF's files, as `git show` reads them; no snippet is held (a REF before S368 has
    none of S368's)."""
    return {p: subprocess.run(["git", "-C", tree, "show", f"{ref}:{p}"], check=True,
                              capture_output=True, text=True).stdout for p in SOURCES}


def vector_of(header, source, mopup_from_tree=False):
    """The weights a bound reads: the sources' constants, the header's over them."""
    w = {}
    for path in ("src/eval_tables.hpp", "src/evaluation.cpp"):
        w.update(weights_of(source[path]))
    for name in refit.REACHES:
        w[name] = refit.reach_values(source["src/evaluation.cpp"], name)
    if header != "HEAD":
        emitted = weights_of(open(header).read())
        if mopup_from_tree:
            emitted = {n: v for n, v in emitted.items() if not n.startswith("mopup_")}
        for name, values in emitted.items():
            if name in w and len(w[name]) != len(values):
                raise Refused(f"{header}: {name} holds {len(values)} values, the sources {len(w[name])}")
        w.update(emitted)
    return w


def head_of(tree):
    return subprocess.run(["git", "-C", tree, "rev-parse", "--short", "HEAD"], check=True,
                          capture_output=True, text=True).stdout.strip()


def sha256_of(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def label_of(header):
    return "the tree's own constants" if header == "HEAD" else f"{header}, sha256 {sha256_of(header)}"


# The self-test's plants stand on a fixed vector, not on the tree's: a `between` plant is
# found by raising one array from where the form before S368 holds, and a tree S368 admits
# past that form (a refit's paste) has no such start (S384). Its random vectors are drawn
# around the tree's own vector again since S396: random_vector redraws every value the four
# bounds read, so a base gives them only its keys, widths and reaches, and those are what a
# later change under src/ moves; held to the fixture, nothing would fail when the fixture
# stopped matching the tree, and re-deriving it at a commit whose constants the form before
# S368 refuses gives the plants no start. FIXTURE is 5c695bf's constants, those S368 was
# written against, as vector_of reads them. A golden
# (DEC-142): FIXTURE_SHA256 is its sha256, re-derived from the tree's root by
#   d=$(mktemp -d) && git archive 5c695bf src | tar -x -C "$d" && python3 -I -c 'import sys; sys.path.insert(0, "adocs/data"); import S368_bounds as s; sys.stdout.write(s.fixture_text(s.vector_of("HEAD", s.tree_sources(sys.argv[1], True))))' "$d" > adocs/data/S384_fixture_5c695bf.json
# and never re-read from a run; it changes only if vector_of, or a reader under it, does.
FIXTURE = os.path.join(HERE, "S384_fixture_5c695bf.json")
FIXTURE_SHA256 = "42ad3d2f41fd888ac17c4f6e99de0ac7b4d5083587411da412b75f61c019cf93"


def fixture_text(w):
    """W as FIXTURE holds it: one array a line, names sorted."""
    return "{\n" + ",\n".join(f"{json.dumps(n)}: {json.dumps(w[n])}" for n in sorted(w)) + "\n}\n"


def fixture_vector():
    """FIXTURE's vector, refused unless its sha256 is FIXTURE_SHA256."""
    digest = sha256_of(FIXTURE)
    if digest != FIXTURE_SHA256:
        raise Refused(f"{os.path.basename(FIXTURE)} reads sha256 {digest}, not {FIXTURE_SHA256}")
    with open(FIXTURE) as handle:
        return json.load(handle)


# ------------------------------------------------------------------------------ enumerate

def enumerate_cmd(args):
    source = tree_sources(args.tree, args.worktree)
    bad = 0
    for header in args.headers:
        w = vector_of(header, source, args.mopup_from_tree)
        model, form, before = enumerated(w), closed(w), refit.before_s368_of(w)
        print(f"== {label_of(header)}" + (" (mop-up the tree's)" if args.mopup_from_tree else ""))
        print(f"   {'bound':<24} {'enumerated':>11} {'S368 form':>10} {'before S368':>12} {'limit':>6}")
        for name in BOUNDS:
            verdict = "holds" if form[name] <= HALF else "over"
            agree = "" if model[name] == form[name] else "  DISAGREE"
            bad += model[name] != form[name]
            print(f"   {name:<24} {model[name]:>11} {form[name]:>10} {before[name]:>12} {HALF:>6} {verdict}{agree}")
        print(f"   room of stage_one_with_mopup: {HALF - form['stage_one_with_mopup']} "
              f"(before S368: {HALF - before['stage_one_with_mopup']})")
    print("enumerate: " + ("agree" if not bad else f"{bad} disagreements"))
    return 1 if bad else 0


# ------------------------------------------------------------------------------- compiler

def apply_weights(weights, root):
    """Write WEIGHTS (name -> values) over ROOT/src/eval_tables.hpp and evaluation.cpp:
    each name defined exactly once across the two, its width unchanged, or refused."""
    paths = [os.path.join(root, "src", f) for f in ("eval_tables.hpp", "evaluation.cpp")]
    texts = [open(p).read() for p in paths]
    for name, values in weights.items():
        patterns = (
            ("define", re.compile(rf"^(#define {name}\s+)(-?\d+)$", re.M)),
            ("array", re.compile(rf"^((?:static )?(?:constexpr|const) int {name}(\[[^=]*\]) = \{{)(.*?)(\}};)",
                                 re.M | re.S)),
            ("scalar", re.compile(rf"^((?:static )?(?:constexpr|const) int {name} = )(-?\d+)(;)", re.M)),
        )
        found = [(i, kind, m) for i, text in enumerate(texts) for kind, pattern in patterns
                 for m in pattern.finditer(text)]
        if len(found) != 1:
            raise Refused(f"{name} is defined {len(found)} times in the sources, not once")
        i, kind, m = found[0]
        text = texts[i]
        if kind == "define":
            if len(values) != 1:
                raise Refused(f"#define {name} takes one value, not {len(values)}")
            text = text[:m.start(2)] + str(values[0]) + text[m.end(2):]
        elif kind == "scalar":
            if len(values) != 1:
                raise Refused(f"{name} takes one value, not {len(values)}")
            text = text[:m.start(2)] + str(values[0]) + text[m.end(2):]
        else:
            old = re.findall(r"-?\d+", re.sub(r"//[^\n]*", "", m.group(3)))
            if len(old) != len(values):
                raise Refused(f"{name} holds {len(old)} values in the sources and {len(values)} emitted")
            dims = [int(d) for d in re.findall(r"\[(\d+)\]", m.group(2))]
            if len(dims) == 2:
                rows = [values[r * dims[1]:(r + 1) * dims[1]] for r in range(dims[0])]
                body = "\n" + ",\n".join("  {" + ", ".join(map(str, row)) + "}" for row in rows) + "\n"
            else:
                body = ", ".join(map(str, values))
            text = text[:m.start(3)] + body + text[m.end(3):]
        texts[i] = text
    for path, text in zip(paths, texts):
        with open(path, "w") as handle:
            handle.write(text)


def export_src(tree, ref, scratch):
    """TREE's src/ as it stands, or REF's by git archive, into SCRATCH/src."""
    if ref:
        archive = subprocess.run(["git", "-C", tree, "archive", ref, "src"], check=True, capture_output=True)
        subprocess.run(["tar", "-x", "-C", scratch], input=archive.stdout, check=True)
    else:
        shutil.copytree(os.path.join(tree, "src"), os.path.join(scratch, "src"))


def compile_probe(root, cxx, defines):
    """src/evaluation.cpp under ROOT compiled -fsyntax-only with a probe naming every
    bound the source declares: ({name: compiler's value}, [failed asserts' names],
    the compiler's output)."""
    tables = open(os.path.join(root, "src", "eval_tables.hpp")).read()
    evaluation = open(os.path.join(root, "src", "evaluation.cpp")).read()
    declared = [n for n in BOUNDS
                if re.search(rf"^static constexpr int {CONSTANT[n]} =", tables + evaluation, re.M)]
    probe = os.path.join(root, "s368_probe.cpp")
    with open(probe, "w") as handle:
        handle.write(f'#include "{os.path.join(root, "src", "evaluation.cpp")}"\n')
        for name in declared:
            handle.write(f"template <int V> struct s368_{name};\n"
                         f"s368_{name}<{CONSTANT[name]}> s368_probe_{name};\n")
    result = subprocess.run([cxx, "-std=gnu++20", "-fsyntax-only", "-I", os.path.join(root, "src")]
                            + [f"-D{d}" for d in defines] + [probe],
                            capture_output=True, text=True, timeout=600)
    text = result.stdout + result.stderr
    values = {}
    for name in declared:
        found = set(re.findall(rf"s368_{name}<(-?\d+)>", text))
        if len(found) != 1:
            raise Refused(f"the compiler named {name} {sorted(found) or 'nowhere'}:\n{text[-1500:]}")
        values[name] = int(found.pop())
    failed = set()
    for line in text.splitlines():
        if "static assertion failed" not in line:
            continue
        names = [n for message, n in MESSAGES if message in line]
        if len(names) != 1:
            raise Refused(f"a static_assert this reading does not name: {line.strip()}")
        failed.add(names[0])
    other = [line for line in text.splitlines() if "error:" in line and "static assertion failed" not in line
             and "s368_" not in line]
    if other:
        raise Refused("the compile failed on something other than a static_assert or the probe:\n"
                      + "\n".join(other[:10]))
    return values, sorted(failed), text


def compiled(tree, ref, weights, cxx, defines):
    """Compile TREE's (or REF's) src with WEIGHTS applied: (values, failed)."""
    with tempfile.TemporaryDirectory(prefix="s368_") as scratch:
        export_src(tree, ref, scratch)
        if weights:
            apply_weights(weights, scratch)
        values, failed, _text = compile_probe(scratch, cxx, defines)
    return values, failed


def emitted_weights(header, mopup_from_tree):
    if header == "HEAD":
        return {}
    w = weights_of(open(header).read())
    if mopup_from_tree:
        w = {n: v for n, v in w.items() if not n.startswith("mopup_")}
    return w


def compiler_cmd(args):
    source = ref_sources(args.tree, args.ref) if args.ref else tree_sources(args.tree, worktree=True)
    bad = 0
    for header in args.headers:
        w = vector_of(header, source, args.mopup_from_tree)
        values, failed = compiled(args.tree, args.ref, emitted_weights(header, args.mopup_from_tree),
                                  args.cxx, args.define)
        before = refit.before_s368_of(w)
        s368 = "psqt_fits_packed" in values or "mobility_threats" in values
        reading = closed(w) if s368 else before
        model = enumerated(w) if s368 else {n: "" for n in BOUNDS}
        where = f"{args.ref}'s src (before S368)" if args.ref else f"{args.tree}'s working src"
        print(f"== {label_of(header)} under {where}" + (" (mop-up the tree's)" if args.mopup_from_tree else "")
              + (f", -D{' -D'.join(args.define)}" if args.define else ""))
        print(f"   {'bound':<24} {'compiler':>9} {'enumerated':>11} {'closed form':>12} {'limit':>6}")
        for name in BOUNDS:
            if name not in values:
                print(f"   {name:<24} {'(no constant)':>9} {'':>11} {reading[name]:>12} {HALF:>6}")
                continue
            ok = values[name] == reading[name] and (not s368 or values[name] == model[name])
            bad += not ok
            print(f"   {name:<24} {values[name]:>9} {model[name]!s:>11} {reading[name]:>12} {HALF:>6} "
                  f"{'holds' if values[name] <= HALF else 'over'}{'' if ok else '  DISAGREE'}")
        expected = sorted(n for n in BOUNDS if reading[n] > HALF)
        listed = [n for n in failed if n in BOUNDS]
        if listed != expected:
            bad += 1
            print(f"   DISAGREE: the compiler fails {listed or 'nothing'}, the reading {expected or 'nothing'}")
        print(f"   failed static_asserts: {', '.join(failed) or '(none)'}")
    print("compiler: " + ("agree" if not bad else f"{bad} disagreements"))
    return 1 if bad else 0


# --------------------------------------------------------------------------------- plants

QUEEN_TABLE = 4 * 64
SEARCH_TOP = 1 << 16


def smallest(predicate, low, high):
    """The smallest v in [LOW, HIGH] with PREDICATE(v), PREDICATE false at LOW and true at
    HIGH and monotone between: a bisection."""
    if predicate(low) or not predicate(high):
        raise Refused(f"no edge in [{low}, {high}]")
    while high - low > 1:
        middle = (low + high) // 2
        if predicate(middle):
            high = middle
        else:
            low = middle
    return high


def plant_plans(w):
    """S368's accept (3) plants as (name, bound, kind, make, start): MAKE(v) the arrays the
    plant changes, one parameter at v, every bound monotone in v from START upward."""
    def queen_square(v):
        values = list(w["psqt_mg"])
        values[QUEEN_TABLE] = v
        return {"psqt_mg": values}

    def every_queen_square(v):
        values = list(w["psqt_mg"])
        values[QUEEN_TABLE:QUEEN_TABLE + 64] = [v] * 64
        return {"psqt_mg": values}

    def king_own(v):
        return {"passed_king_own_mg": [v] * len(w["passed_king_own_mg"])}

    def mopup_kings(v):
        values = list(w["mopup_mg"])
        values[1] = v
        return {"mopup_mg": values}

    def queen_mobility(v):
        return {"mobility_queen_mg": [v] * len(w["mobility_queen_mg"])}

    psqt_top = max(abs(x) for x in w["psqt_mg"] + w["psqt_eg"])
    mobility_top = max(abs(x) for t in MOBILITY_TYPES for h in HALVES for x in w[f"mobility_{t}_{h}"])
    king_top = max(abs(x) for x in w["passed_king_own_mg"] + w["passed_king_own_eg"]
                   + w["passed_king_enemy_mg"] + w["passed_king_enemy_eg"])
    return (("psqt_fits_packed_between", "psqt_fits_packed", "between", queen_square, psqt_top),
            ("psqt_fits_packed_past", "psqt_fits_packed", "past", every_queen_square, psqt_top),
            ("stage_one_bound_between", "stage_one_bound", "between", king_own, king_top),
            ("stage_one_bound_past", "stage_one_bound", "past", king_own, king_top),
            ("stage_one_with_mopup_between", "stage_one_with_mopup", "between", mopup_kings,
             max(abs(x) for x in w["mopup_mg"] + w["mopup_eg"])),
            ("stage_one_with_mopup_past", "stage_one_with_mopup", "past", mopup_kings,
             max(abs(x) for x in w["mopup_mg"] + w["mopup_eg"])),
            ("mobility_threats_between", "mobility_threats", "between", queen_mobility, mobility_top),
            ("mobility_threats_past", "mobility_threats", "past", queen_mobility, mobility_top))


def with_arrays(w, arrays):
    trial = dict(w)
    trial.update(arrays)
    return trial


def plant_specs(w):
    """Each plan's smallest value, by the closed forms: for `between` the smallest v at
    which the form before S368 refuses the bound, which must leave every bound S368
    proves holding; for `past` the smallest v at which S368's form refuses it (the
    mop-up plant's stage_one_bound still holding). Returns (name, bound, kind, make, v,
    S368's values, the values before S368)."""
    out = []
    for name, bound, kind, make, start in plant_plans(w):
        if kind == "between":
            v = smallest(lambda x: refit.before_s368_of(with_arrays(w, make(x)))[bound] > HALF,
                         start, SEARCH_TOP)
        else:
            v = smallest(lambda x: closed(with_arrays(w, make(x)))[bound] > HALF, start, SEARCH_TOP)
        trial = with_arrays(w, make(v))
        now, before = closed(trial), refit.before_s368_of(trial)
        if kind == "between" and any(now[n] > HALF for n in BOUNDS):
            raise Refused(f"{name}: at {v} S368's form refuses {[n for n in BOUNDS if now[n] > HALF]} too")
        if bound == "stage_one_with_mopup" and now["stage_one_bound"] > HALF:
            raise Refused(f"{name}: at {v} stage_one_bound is over too")
        out.append((name, bound, kind, make, v, now, before))
    return out


def header_text(arrays, note):
    """ARRAYS in the tuner's emitted shapes, which weights_of() and the applier read."""
    lines = [f"// S368's accept (3) plant: {note}", ""]
    for name, values in arrays.items():
        if name.startswith("psqt_"):
            lines.append(f"static constexpr int {name}[6][64] = {{")
            for t in range(6):
                lines.append("  {" + ", ".join(str(v) for v in values[t * 64:(t + 1) * 64]) + "}"
                             + ("," if t < 5 else ""))
            lines.append("};")
        else:
            lines.append(f"constexpr int {name}[{len(values)}] = {{{', '.join(map(str, values))}}};")
    return "\n".join(lines) + "\n"


def plants_cmd(args):
    if os.path.exists(args.out):
        raise Refused(f"{args.out} exists; a plant is never written over")
    w = vector_of("HEAD", tree_sources(args.tree, args.worktree))
    # Without this, such a tree reaches plant_specs and smallest refuses with only "no edge in
    # [start, top]" (S396). Every bound has a `between` plan, and each plan's start keeps that
    # bound's form before S368 at or above the tree's, so every bound listed here has none.
    before = refit.before_s368_of(w)
    over = [f"{n} {before[n]}" for n in BOUNDS if before[n] > HALF]
    if over:
        raise Refused(f"{args.tree}'s constants ({'working sources' if args.worktree else 'HEAD'}) are past the "
                      f"form before S368 already ({', '.join(over)}, over {HALF}): a `between` plant raises one "
                      "array from the tree's constants until that form refuses, so it has no start here, and no "
                      "plant is written; plant on a tree whose constants that form holds, as the self-test does on "
                      f"{os.path.basename(FIXTURE)} (S384)")
    specs = plant_specs(w)
    os.makedirs(args.out)
    report = ["# S368's accept (3) plants, from the tree's constants, each one array changed, the",
              "# smallest value that lands it, read by S126_refit.py's closed forms (S368's and before).",
              f"# tree at {head_of(args.tree)}, its {'working sources' if args.worktree else 'HEAD'}",
              "# name                          array                value  S368 form  before S368  expected",
              ]
    for name, bound, kind, make, v, now, before in specs:
        arrays = make(v)
        path = os.path.join(args.out, f"{name}.hpp")
        note = (f"{bound}, {kind}: {', '.join(arrays)} at {v}; S368's form {now[bound]}, "
                f"before S368 {before[bound]}, limit {HALF}")
        with open(path, "w") as handle:
            handle.write(header_text(arrays, note))
        expected = ("fails under the form before S368 by name, compiles under S368's" if kind == "between"
                    else "fails under S368's form by name")
        report.append(f"{name:<31} {','.join(arrays):<20} {v:>6} {now[bound]:>10} {before[bound]:>12}  "
                      f"{expected}; sha256 {sha256_of(path)}")
    with open(os.path.join(args.out, "plants.txt"), "w") as handle:
        handle.write("\n".join(report) + "\n")
    print("\n".join(report))
    return 0


def accept3_cmd(args):
    listing = os.path.join(args.plants, "plants.txt")
    names = [line.split()[0] for line in open(listing) if line.strip() and not line.startswith("#")]
    if len(names) != 8:
        raise Refused(f"{listing} names {len(names)} plants, not 8")
    rows, bad = [], 0
    cases = [("HEAD", None)] + [(n, os.path.join(args.plants, f"{n}.hpp")) for n in names]
    for name, path in cases:
        weights = weights_of(open(path).read()) if path else {}
        _v_old, failed_old = compiled(args.tree, args.ref, weights, args.cxx, [])
        v_new, failed_new = compiled(args.tree, None, weights, args.cxx, [])
        if path is None:
            ok = not failed_old and not failed_new
            want = "both forms compile"
        else:
            bound = next(b for b in BOUNDS if name.startswith(b + "_"))
            if name.endswith("_between"):
                ok = bound in failed_old and not failed_new
                want = f"before S368 fails {bound}; S368's compiles"
            else:
                ok = bound in failed_new
                want = f"S368's fails {bound}"
        bad += not ok
        rows.append(f"{name:<31} before S368: {', '.join(failed_old) or 'compiles':<44} "
                    f"S368: {', '.join(failed_new) or 'compiles':<44} {'as expected' if ok else 'MISSED'} ({want})")
    print(f"accept (3): REF {args.ref} (before S368) and {args.tree}'s working src (S368), plain, -fsyntax-only")
    print("\n".join(rows))
    print("accept3: " + ("seen, every case as expected" if not bad else f"{bad} cases missed"))
    return 1 if bad else 0


# ------------------------------------------------------------------------------ self-test

# The arrays `groups` counts as `pawns`, which add nothing on the boards mop-up reads.
PAWN_ARRAYS = ("passed_pawn", "pawn_structure") + PASSER_ARRAYS + DISTANCE_ARRAYS + STRUCTURE_ARRAYS
PAWN_FREE_VECTORS = 100
# Every array the four bounds read, in the order random_vector draws them: the seeded draws
# depend on that order.
BOUND_ARRAYS = tuple(["psqt_mg", "psqt_eg"]
                     + [f"{n}_{h}" for h in HALVES for n in
                        ("passed_pawn", "pawn_structure", "piece_placement", "outpost", "space", "mopup")
                        + PASSER_ARRAYS + DISTANCE_ARRAYS + STRUCTURE_ARRAYS + THREAT_ONE_CELL
                        + ("threat_piece", "threat_king")
                        + tuple(f"mobility_{t}" for t in MOBILITY_TYPES)])


def random_vector(base, rng, pawns=True):
    """BASE with every array the four bounds read redrawn: signs mixed, one-signed, or
    zero, magnitudes up to a few hundred, so the closed forms' maxima and minima move.
    Without PAWNS every pawn array is then zero, as on a board mop-up adds on: with them,
    fifteen men a side over fourteen pawn arrays outweigh mop-up's 25 adds, and none of
    the 300 draws puts mop-up of either sign beside the pieces above stage one (S396)."""
    w = dict(base)
    for name in BOUND_ARRAYS:
        size = len(base[name])
        top = rng.choice((0, 3, 40, 300))
        shape = rng.choice(("mixed", "positive", "negative"))
        lo, hi = {"mixed": (-top, top), "positive": (0, top), "negative": (-top, 0)}[shape]
        w[name] = [rng.randint(lo, hi) for _ in range(size)]
    if not pawns:
        for name in PAWN_ARRAYS:
            for h in HALVES:
                w[f"{name}_{h}"] = [0] * len(base[f"{name}_{h}"])
    return w


def shape_of(w):
    """What random_vector keeps of its base: every name, each array's width, the reaches."""
    return {n: v if n in refit.REACHES else len(v) for n, v in w.items()}


def negative_mopup_sets(w):
    """Whether mop-up's most negative sum, negated, beside the pieces is above stage one
    and above the pieces beside mop-up's most positive sum, in either half: a vector on
    which a mop-up reach that forgets its negative side reads stage_one_with_mopup low.
    Mop-up's two sums are read from its adds, not from `groups`' reach of it."""
    halves = []
    for h in HALVES:
        g = groups(w, h)
        pieces = sum(v for k, v in g.values() if k == "pieces")
        pawns = sum(v for k, v in g.values() if k == "pawns")
        high, low = extremes([[v] for r, v in zip(MOPUP_REACH, w[f"mopup_{h}"]) for _ in range(r)])
        halves.append((pieces, pawns, high, low))
    others = max(max(p + q, p + high) for p, q, high, _low in halves)
    return any(p - low > others for p, _q, _high, low in halves)


def self_test():
    tree = os.path.abspath(os.path.join(HERE, "..", ".."))
    failures = []

    def check(condition, what):
        if not condition:
            failures.append(what)

    source = tree_sources(tree, worktree=True)
    try:
        refit.source_of(tree, worktree=True)
    except refit.Refused as error:
        failures.append(f"S126_refit.py's snippets: {error}")
    base = vector_of("HEAD", source)
    check(base["space_reach"] == [24, 24 * 8, 24 * 15], f"space_reach read as {base['space_reach']}")
    model, form, before = enumerated(base), closed(base), refit.before_s368_of(base)
    for name in BOUNDS:
        check(model[name] == form[name], f"the tree's constants, {name}: model {model[name]}, form {form[name]}")
        check(form[name] <= before[name], f"the tree's constants, {name}: S368 {form[name]} above {before[name]}")
    tree_shape = shape_of(base)

    def vector_checks(w, label):
        check(shape_of(w) == tree_shape, f"{label} is not drawn at the tree's names, widths and reaches")
        model, form, before = enumerated(w), closed(w), refit.before_s368_of(w)
        for name in BOUNDS:
            check(model[name] == form[name], f"{label}, {name}: model {model[name]}, form {form[name]}")
            check(form[name] <= before[name], f"{label}, {name}: S368 {form[name]} above {before[name]}")

    rng = random.Random(368)
    for i in range(300):
        vector_checks(random_vector(base, rng), f"random vector {i}")
    rng = random.Random(396)
    negative = 0
    for i in range(PAWN_FREE_VECTORS):
        w = random_vector(base, rng, pawns=False)
        vector_checks(w, f"pawn-free vector {i}")
        negative += negative_mopup_sets(w)
    check(negative > 0, "no pawn-free vector puts a negative mop-up beside the pieces above stage one")
    fixed = fixture_vector()
    for name, bound, kind, make, v, now, then in plant_specs(fixed):
        here, below = with_arrays(fixed, make(v)), with_arrays(fixed, make(v - 1))
        if kind == "between":
            check(refit.before_s368_of(here)[bound] > HALF and all(x <= HALF for x in closed(here).values()),
                  f"plant {name} at {v} is not between the forms")
            check(refit.before_s368_of(below)[bound] <= HALF, f"plant {name}: {v} is not the smallest value")
        else:
            check(closed(here)[bound] > HALF and closed(below)[bound] <= HALF,
                  f"plant {name} at {v} is not the first value past S368's form")
        check(enumerated(here)[bound] == closed(here)[bound], f"plant {name}: the model and the form disagree")
        parsed = weights_of(header_text(make(v), "self-test"))
        check(parsed == make(v), f"plant {name}: its header reads back {sorted(parsed)}")
    with tempfile.TemporaryDirectory(prefix="s368_selftest_") as scratch:
        os.makedirs(os.path.join(scratch, "src"))
        for path in ("eval_tables.hpp", "evaluation.cpp"):
            shutil.copy(os.path.join(tree, "src", path), os.path.join(scratch, "src", path))
        fitted = {array: base[array] for _group, arrays, _free in refit.GROUPS for array, _cells in arrays}
        apply_weights(fitted, scratch)
        again = {}
        for path in ("eval_tables.hpp", "evaluation.cpp"):
            again.update(weights_of(open(os.path.join(scratch, "src", path)).read()))
        moved = sorted(n for n in fitted if again.get(n) != fitted[n])
        check(not moved, f"the applier moved {moved}")
        try:
            apply_weights({"passed_pawn_mg": [1, 2, 3]}, scratch)
            failures.append("the applier wrote a three-wide passed_pawn_mg")
        except Refused:
            pass
        # plants on a tree past the form before S368, at constants that are not the tree's:
        # every array the four bounds read at zero, so no constant, reach or width of the tree
        # moves a bound, but a king's distance at KING and mop-up's kings weight at 1, which
        # keeps stage_one_with_mopup's value apart from stage_one_bound's. At 200 S368's form
        # holds (15 x 7 x 200) and the one before refuses (2 x 15 x 7 x 200), a refit's case,
        # which a refusal read through S368's form misses; at 1000 both refuse. Inputs, not
        # goldens: what each reads is checked here before plants is asked. The refusal must
        # name each bound the form before S368 refuses, with its value, and only those, psqt
        # and mobility being zero (S396, after its fast check).
        shutil.copy(os.path.join(tree, "src", "evaluation.hpp"), os.path.join(scratch, "src", "evaluation.hpp"))
        planted = {n: [0] * len(base[n]) for n in BOUND_ARRAYS}
        planted["mopup_mg"][1] = 1
        apply_weights(planted, scratch)
        for king, s368_holds in ((200, True), (1000, False)):
            planted["passed_king_own_mg"] = [king] * len(base["passed_king_own_mg"])
            apply_weights({"passed_king_own_mg": planted["passed_king_own_mg"]}, scratch)
            w = vector_of("HEAD", tree_sources(scratch, worktree=True))
            now, then = closed(w), refit.before_s368_of(w)
            label = f"plants on a tree past the form before S368, a king's distance at {king}"
            check(all(w[n] == planted[n] for n in planted)
                  and all(now[n] <= HALF for n in BOUNDS) == s368_holds
                  and [n for n in BOUNDS if then[n] > HALF] == ["stage_one_bound", "stage_one_with_mopup"],
                  f"{label}: the planted tree reads S368's form {now}, the one before {then}")
            over = ", ".join(f"{n} {then[n]}" for n in BOUNDS if then[n] > HALF)
            out = os.path.join(scratch, f"plants_{king}")
            try:
                plants_cmd(argparse.Namespace(tree=scratch, out=out, worktree=True))
                failures.append(f"{label}: plants wrote")
            except Refused as error:
                check(f"past the form before S368 already ({over}, over {HALF})" in str(error)
                      and not os.path.exists(out), f"{label}: refused as {error}")
    for f in failures[:20]:
        print(f"FAIL {f}")
    print(f"self-test: {len(failures)} failures; the tree's constants, 300 random vectors and "
          f"{PAWN_FREE_VECTORS} pawn-free ones at the tree's widths and reaches ({negative} of them a "
          f"negative mop-up above stage one), 8 plants on {os.path.basename(FIXTURE)}, the applier, "
          "plants' refusal")
    return 1 if failures else 0


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    parser = argparse.ArgumentParser(description="S368's reader of the overflow proofs.")
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("enumerate")
    c.add_argument("headers", nargs="+")
    c.add_argument("--tree", required=True)
    c.add_argument("--worktree", action="store_true")
    c.add_argument("--mopup-from-tree", action="store_true")
    c = sub.add_parser("compiler")
    c.add_argument("headers", nargs="+")
    c.add_argument("--tree", required=True)
    c.add_argument("--ref", default="")
    c.add_argument("--mopup-from-tree", action="store_true")
    c.add_argument("--cxx", default=os.environ.get("FEASIBLE_CXX", "c++"))
    c.add_argument("-D", dest="define", action="append", default=[])
    c = sub.add_parser("plants")
    c.add_argument("--tree", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--worktree", action="store_true")
    c = sub.add_parser("accept3")
    c.add_argument("--tree", required=True)
    c.add_argument("--ref", required=True)
    c.add_argument("--plants", required=True)
    c.add_argument("--cxx", default=os.environ.get("FEASIBLE_CXX", "c++"))
    args = parser.parse_args(argv)
    return {"enumerate": enumerate_cmd, "compiler": compiler_cmd, "plants": plants_cmd,
            "accept3": accept3_cmd}[args.command](args)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (Refused, refit.Refused) as error:
        print(f"refused: {error}")
        sys.exit(1)
