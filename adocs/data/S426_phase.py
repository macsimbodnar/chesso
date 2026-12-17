#!/usr/bin/env python3
"""S426: the game-phase weights derived from the engine's own fitted values (DEC-413).

    python3 -I -B adocs/data/S426_phase.py [--tree TREE] [--rev REV] [--positions FILE]
                                           [--stride N] [--header NAME=PATH]... [--no-defaults]
    python3 -I -B adocs/data/S426_phase.py --check [--tree TREE] [--rev REV]
    python3 -I -B adocs/data/S426_phase.py --mobility-check CELLS [--positions FILE]

`--check` reads the tree alone, no positions and no header, and exits 0 when
phase_value and GAME_PHASE_MAX are the derivation's (section 5, uniform means:
the occupancy means need a machine-local file, and on every input read so far
the two give the same vector, which a full run prints), men_in_phase_units()
reads phase_value, and tools/error_profile.py's copy of GAME_PHASE_MAX is the
tree's; 1 otherwise. `--mobility-check` holds this script's mobility count to
the engine's, read by adocs/data/S426_mobility.cpp from a trace build: every
man's cell, position by position; exit 1 on any difference.

Reads the tree's constants -- the five piece defines and psqt_mg / psqt_eg in
src/eval_tables.hpp, the four mobility tables in src/evaluation.cpp, phase_value,
men_in_phase_units() and GAME_PHASE_MAX -- and every fitted header it is given
(tools/tuner's emitted fit.hpp, which carries the same arrays), and prints, for
each, every candidate derivation of the weights of knight, bishop, rook and queen.
Standard library only; nothing is built or run.

WHAT A PIECE IS WORTH HERE. The material accumulator is untapered and the tables
are tapered, so a piece's middlegame worth is its define plus its psqt_mg cell
plus its mobility_mg cell, and its endgame worth the same with the _eg halves.
The define alone is not identified: the tuner's material/table gauge moves c
between a define and every cell of its two tables, and its mobility levels move
c between a mobility table half and the same half of the piece-square table
(tools/tuner_groups.hpp gauges(), tools/tuner.cpp --hold-levels). So

    V_mg(t) = define(t) + mean psqt_mg[t] + mean mobility_mg[t]
    V_eg(t) = define(t) + mean psqt_eg[t] + mean mobility_eg[t]

is what the fit determines, whatever the gauges hold, for any weighted means.
The means are taken two ways: uniform over the cells (the squares a man of the
type can stand on; every count), and by occupancy -- each man of the type in a
sample of the project's own quiet positions (the held-out qs view S126 stopped
on) at his square and his mobility count. The mobility count is S121's,
re-implemented here from src/evaluation.cpp's prose: attacked squares holding
no own man and attacked by no enemy pawn, and for a man pinned to his own king
only those on the pin line. `--mobility-check` holds it to the engine's trace;
the stored phase column is read against the tree's weights, which a corpus
written under other weights does not match.

THE CANDIDATES. A value V (one of: the define alone; define + cell mean; define
+ cell mean + mobility mean; each by uniform or occupancy means) at a half
(mg, eg, mean = (mg + eg) / 2, swing = mg - eg), a scaling (u_minor: V over the
mean of knight and bishop; u_knight: over the knight; u_small: over the
smallest of the four; t24: 24 V over the start's sum, 2 (2 V_N + 2 V_B + 2 V_R +
V_Q)), rounded to the nearest integer, halves up. The total is the start's sum
of the rounded weights. Pawns and kings stay 0 by the phase's definition; the
pawn's own ratio is printed to show whether rounding would give it 0 anyway.

THE SCORE CHANGE. For each distinct derived vector, the change in the tapered
part of the score the derivation reads (the piece-square pair, pawns and kings
included, and the mobility pair) on the sample, at the tree's tables, between
the tree's phase and the vector's: (mg - eg) (phi_new - phi_old) per pair. The
other tapered terms (pawn families, placement, threats, king safety, mop-up,
tempo) move too and are not in it.

HOW THE RESULT WAS CHOSEN, AND WHAT DECIDES IT. The rule for the total -- the
smallest T at which every count of men keeps its share within one step, 1/T --
was stated after the scan in section 4 was seen, so that section prints the
whole scan, T 12 to 64. The half read decides the result: the same rule on the
occupancy worths gives 40, {2, 2, 3, 6}, on the mean of the two halves, the one
used, and 18, {1, 1, 1, 3}, on mg alone, 22, {1, 1, 2, 3}, on eg alone.
"""
import argparse
import hashlib
import math
import os
import re
import subprocess
import sys

TYPES = ("pawn", "knight", "bishop", "rook", "queen", "king")
PIECES = (1, 2, 3, 4)
MOBILITY_NAMES = ("knight", "bishop", "rook", "queen")
MOBILITY_WIDTH = (9, 14, 15, 28)
DEFINES = ("PAWN", "KNIGHT", "BISHOP", "ROOK", "QUEEN")

# Relative to the repository root; a missing file is skipped and said.
DEFAULT_HEADERS = (
    ("pre-S126 start", ".tuning/s126/l2/pre/k/k.hpp"),
    ("S126 landed (r2 m300)", ".tuning/s126/l2/fit/r2_m300/e20000/fit.hpp"),
    ("S126 r1 m275", ".tuning/s126/l2/fit/r1_m275/e20000/fit.hpp"),
    ("S126 lambda 0.5 trial", ".tuning/s126/l2/trial_lambda_half/r1_m300/e20000/fit.hpp"),
    ("S457 density fit", ".tuning/s126/close/density/fit/fit.hpp"),
    ("S126 first corpus r2 m325", ".tuning/s126/fit/r2_m325/e20000/fit.hpp"),
)
DEFAULT_POSITIONS = ".tuning/s126/l2/corpus/fixed_qs.tsv"


def find_root():
    here = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isfile(os.path.join(here, "src", "eval_tables.hpp")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            return os.getcwd()
        here = parent


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    return re.sub(r"//[^\n]*", " ", text)


def parse_defines(text):
    out = {}
    for name in DEFINES:
        m = re.search(r"^#define\s+%s\s+(-?\d+)\s*$" % name, text, flags=re.M)
        if m:
            out[name] = int(m.group(1))
    return out


def parse_array(code, name):
    """The integers of `name`'s initializer, flattened; None if absent."""
    m = re.search(r"\b%s\s*(\[[^\]]*\]\s*)+=\s*\{" % re.escape(name), code)
    if not m:
        return None
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(code[i], 0)
        i += 1
    return [int(x) for x in re.findall(r"-?\d+", code[m.end():i - 1])]


def tables_from(texts):
    """Defines, psqt and mobility from one or more source texts."""
    defines, arrays = {}, {}
    for text in texts:
        defines.update(parse_defines(text))
        code = strip_comments(text)
        for name in ["psqt_mg", "psqt_eg"] + ["mobility_%s_%s" % (t, h)
                                              for t in MOBILITY_NAMES
                                              for h in ("mg", "eg")]:
            values = parse_array(code, name)
            if values is not None:
                arrays[name] = values
    missing = [d for d in DEFINES if d not in defines]
    missing += [n for n in ["psqt_mg", "psqt_eg"] if n not in arrays]
    missing += ["mobility_%s_%s" % (t, h) for t in MOBILITY_NAMES
                for h in ("mg", "eg") if "mobility_%s_%s" % (t, h) not in arrays]
    if missing:
        raise SystemExit("missing in input: " + ", ".join(missing))
    t = {"pv": [defines[d] for d in DEFINES] + [0]}
    for h in ("mg", "eg"):
        flat = arrays["psqt_" + h]
        assert len(flat) == 384, (h, len(flat))
        t["psqt_" + h] = [flat[64 * k:64 * k + 64] for k in range(6)]
        t["mob_" + h] = [None] + [arrays["mobility_%s_%s" % (n, h)]
                                  for n in MOBILITY_NAMES] + [None]
        for k, n in enumerate(MOBILITY_NAMES):
            assert len(t["mob_" + h][k + 1]) == MOBILITY_WIDTH[k], n
    return t


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_src(root, rel, rev):
    """A tree file as the working tree has it, or as `git show REV:rel` does."""
    if rev is None:
        return read(os.path.join(root, rel))
    return subprocess.run(["git", "-C", root, "show", "%s:%s" % (rev, rel)],
                          capture_output=True, text=True, check=True,
                          env=dict(os.environ, GIT_OPTIONAL_LOCKS="0")).stdout


def tree_phase(root, rev):
    """phase_value, men_in_phase_units' multipliers, whether it reads them
    from phase_value, and GAME_PHASE_MAX."""
    tables = strip_comments(read_src(root, "src/eval_tables.hpp", rev))
    phase = parse_array(tables, "phase_value")
    ev = strip_comments(read_src(root, "src/evaluation.cpp", rev))
    m = re.search(r"men_in_phase_units\([^)]*\)\s*\{(.*?)\n\}", ev, flags=re.S)
    units, reads = [0] * 6, []
    for mult, kind in re.findall(
            r"(?:(\d+|phase_value\[W_\w+\])\s*\*\s*)?"
            r"count_bits\(bitboards\[base \+ W_(\w+)\]\)", m.group(1)):
        k = TYPES.index(kind.lower())
        if mult.startswith("phase_value"):
            reads.append(mult == "phase_value[W_%s]" % kind)
            units[k] = phase[k]
        else:
            reads.append(False)
            units[k] = int(mult or 1)
    hpp = read_src(root, "src/evaluation.hpp", rev)
    top = int(re.search(r"#define GAME_PHASE_MAX (\d+)", hpp).group(1))
    return phase, units, bool(reads) and all(reads), top


def tool_phase_max(root, rev):
    """tools/error_profile.py's copy of GAME_PHASE_MAX."""
    text = read_src(root, "tools/error_profile.py", rev)
    found = re.findall(r"^GAME_PHASE_MAX = (\d+)$", text, flags=re.M)
    return int(found[0]) if len(found) == 1 else None


# ---------------------------------------------------------------- the board
# Index 0 is a8 and 63 is h1, as the engine's tables read; a black man reads
# his table at square ^ 56.

def on_board(r, f):
    return 0 <= r < 8 and 0 <= f < 8


KNIGHT_STEPS = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
DIAG = ((-1, -1), (-1, 1), (1, -1), (1, 1))
ORTHO = ((-1, 0), (1, 0), (0, -1), (0, 1))


def parse_fen(fen):
    board = [None] * 64  # (colour 0 white 1 black, type)
    sq = 0
    for ch in fen.split()[0]:
        if ch == "/":
            continue
        if ch.isdigit():
            sq += int(ch)
            continue
        colour = 0 if ch.isupper() else 1
        board[sq] = (colour, "pnbrqk".index(ch.lower()))
        sq += 1
    assert sq == 64, fen
    return board


def ray(board, sq, dirs):
    out = []
    r0, f0 = sq >> 3, sq & 7
    for dr, df in dirs:
        r, f = r0 + dr, f0 + df
        while on_board(r, f):
            s = r * 8 + f
            out.append(s)
            if board[s] is not None:
                break
            r, f = r + dr, f + df
    return out


def attacks(board, sq, kind):
    r0, f0 = sq >> 3, sq & 7
    if kind == 1:
        return [(r0 + dr) * 8 + f0 + df for dr, df in KNIGHT_STEPS
                if on_board(r0 + dr, f0 + df)]
    if kind == 2:
        return ray(board, sq, DIAG)
    if kind == 3:
        return ray(board, sq, ORTHO)
    return ray(board, sq, DIAG + ORTHO)


def pin_lines(board, colour):
    """{pinned square: set of squares on its pin line} for colour's men."""
    king = next(s for s in range(64) if board[s] == (colour, 5))
    kr, kf = king >> 3, king & 7
    out = {}
    for dirs, sliders in ((DIAG, (2, 4)), (ORTHO, (3, 4))):
        for dr, df in dirs:
            r, f, line, blocker = kr + dr, kf + df, [], None
            while on_board(r, f):
                s = r * 8 + f
                line.append(s)
                man = board[s]
                if man is not None:
                    if blocker is None:
                        if man[0] != colour:
                            break
                        blocker = s
                    else:
                        if man[0] != colour and man[1] in sliders:
                            out[blocker] = set(line)
                        break
                r, f = r + dr, f + df
    return out


def men_of(fen):
    """[(colour, type, table square, mobility count or None)] for every man."""
    board = parse_fen(fen)
    pawn_att = [set(), set()]
    for s, man in enumerate(board):
        if man is not None and man[1] == 0:
            r, f = s >> 3, s & 7
            dr = -1 if man[0] == 0 else 1
            for df in (-1, 1):
                if on_board(r + dr, f + df):
                    pawn_att[man[0]].add((r + dr) * 8 + f + df)
    pins = [pin_lines(board, 0), pin_lines(board, 1)]
    out = []
    for s, man in enumerate(board):
        if man is None:
            continue
        colour, kind = man
        table_sq = s if colour == 0 else s ^ 56
        count = None
        if 1 <= kind <= 4:
            count = 0
            line = pins[colour].get(s)
            for a in attacks(board, s, kind):
                if board[a] is not None and board[a][0] == colour:
                    continue
                if a in pawn_att[1 - colour]:
                    continue
                if line is not None and a not in line:
                    continue
                count += 1
            assert count < MOBILITY_WIDTH[kind - 1], (fen, s, count)
        out.append((colour, kind, table_sq, count))
    return out


def load_sample(path, stride):
    sample, mismatched = [], 0
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i % stride:
                continue
            fields = line.rstrip("\n").split("\t")
            men = men_of(fields[0])
            sample.append((men, int(fields[3])))
    return sample


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------- the derivation

def occupancy(sample):
    squares = [[0] * 64 for _ in range(6)]
    counts = [None] + [[0] * w for w in MOBILITY_WIDTH] + [None]
    for men, _ in sample:
        for _, kind, sq, count in men:
            squares[kind][sq] += 1
            if count is not None:
                counts[kind][count] += 1
    return squares, counts


def mean(values, weights=None):
    if weights is None:
        return sum(values) / len(values)
    total = sum(weights)
    return sum(v * w for v, w in zip(values, weights)) / total


def standable(kind):
    return [s for s in range(64) if kind != 0 or 8 <= s < 56]


def worths(t, occ):
    """Per type and half, the parts of a man's worth: cell and mobility means."""
    out = {}
    for kind in range(5):
        row = {"pv": t["pv"][kind]}
        sqs = standable(kind)
        for h in ("mg", "eg"):
            table = t["psqt_" + h][kind]
            row["cell_uni_" + h] = mean([table[s] for s in sqs])
            row["mob_uni_" + h] = 0.0
            row["cell_occ_" + h] = row["mob_occ_" + h] = None
            if kind:
                row["mob_uni_" + h] = mean(t["mob_" + h][kind])
            if occ is not None:
                row["cell_occ_" + h] = mean(table, occ[0][kind])
                row["mob_occ_" + h] = (mean(t["mob_" + h][kind], occ[1][kind])
                                       if kind else 0.0)
        out[kind] = row
    return out


SOURCES = (
    # name, what it adds to the define, gauge-invariant?
    ("P", (), "no: the material/table gauge moves it"),
    ("P+cell.uni", ("cell_uni",), "no: the mobility levels move it"),
    ("P+cell.occ", ("cell_occ",), "no: the mobility levels move it"),
    ("P+cell+mob.uni", ("cell_uni", "mob_uni"), "yes"),
    ("P+cell+mob.occ", ("cell_occ", "mob_occ"), "yes"),
)
HALVES = ("mg", "eg", "mean", "swing")
SCALINGS = ("u_minor", "u_knight", "u_small", "t24", "t40")


def value(row, parts, half):
    if half in ("mg", "eg"):
        v = row["pv"]
        for p in parts:
            x = row["%s_%s" % (p, half)]
            if x is None:
                return None
            v += x
        return v
    mg, eg = value(row, parts, "mg"), value(row, parts, "eg")
    if mg is None:
        return None
    return (mg + eg) / 2 if half == "mean" else mg - eg


def half_up(x):
    return int(math.floor(x + 0.5))


def derive(values, scaling):
    """Ratios for pawn..queen and the rounded weights of the four pieces."""
    n, b, r, q = (values[k] for k in PIECES)
    if scaling == "u_minor":
        unit = (n + b) / 2
    elif scaling == "u_knight":
        unit = n
    elif scaling == "u_small":
        unit = min(n, b, r, q)
    else:
        unit = 2 * (2 * n + 2 * b + 2 * r + q) / int(scaling[1:])
    if unit <= 0:
        return None, None
    ratios = [values[k] / unit for k in range(5)]
    weights = [0] + [half_up(ratios[k]) for k in PIECES] + [0]
    return ratios, weights


def total(weights):
    return 2 * (2 * weights[1] + 2 * weights[2] + 2 * weights[3] + weights[4])


def boundary(ratios):
    """The piece whose ratio sits nearest a rounding boundary, and how near."""
    best = min(PIECES, key=lambda k: abs(ratios[k] - math.floor(ratios[k]) - 0.5))
    return TYPES[best], abs(ratios[best] - math.floor(ratios[best]) - 0.5)


def fmt_w(w):
    return "{%s}" % ", ".join(str(x) for x in w)


# ------------------------------------------------------- the score change

def pairs(t, men):
    psqt_mg = psqt_eg = mob_mg = mob_eg = 0
    for colour, kind, sq, count in men:
        sign = 1 if colour == 0 else -1
        psqt_mg += sign * t["psqt_mg"][kind][sq]
        psqt_eg += sign * t["psqt_eg"][kind][sq]
        if count is not None:
            mob_mg += sign * t["mob_mg"][kind][count]
            mob_eg += sign * t["mob_eg"][kind][count]
    return psqt_mg, psqt_eg, mob_mg, mob_eg


def phase_of(men, weights):
    return sum(weights[kind] for _, kind, _, _ in men)


def quantile(sorted_values, q):
    if not sorted_values:
        return float("nan")
    i = min(len(sorted_values) - 1, max(0, int(round(q * (len(sorted_values) - 1)))))
    return sorted_values[i]


def band_width(top):
    """Five bands over 0..top, the last taking what is left."""
    return (top + 1) // 5


def score_change(t, sample, old, new):
    t_old, t_new = total(old), total(new)
    deltas, moved, by_band = [], 0, {}
    for men, _ in sample:
        p_old = min(phase_of(men, old), t_old) / t_old
        p_new = min(phase_of(men, new), t_new) / t_new
        pm, pe, mm, me = pairs(t, men)
        d = ((pm - pe) + (mm - me)) * (p_new - p_old)
        deltas.append(abs(d))
        moved += p_new != p_old
        band = min(min(phase_of(men, old), t_old) // band_width(t_old), 4)
        by_band.setdefault(band, []).append(abs(d))
    deltas.sort()
    return deltas, moved, by_band


def swing_spread(t, sample):
    out = []
    for men, _ in sample:
        pm, pe, mm, me = pairs(t, men)
        out.append(abs((pm - pe) + (mm - me)))
    out.sort()
    return out


# ------------------------------------------------------- the two checks

def uniform_result(t):
    """Section 5's derivation on uniform means and one input: the weights at
    the smallest T in 12..64 that passes section 4's test, or None."""
    w = worths(t, None)
    vals = [value(w[k], ("cell_uni", "mob_uni"), "mean") for k in range(5)]
    start = 2 * (2 * vals[1] + 2 * vals[2] + 2 * vals[3] + vals[4])
    sh = [v / start for v in vals]
    for T in range(12, 65):
        weights = [0] + [half_up(T * sh[k]) for k in PIECES] + [0]
        errors = [weights[k] / total(weights) - sh[k] for k in PIECES]
        caps = (4, 4, 4, 2)
        worst = max(sum(max(e, 0.0) * c for e, c in zip(errors, caps)),
                    sum(max(-e, 0.0) * c for e, c in zip(errors, caps)))
        if total(weights) == T and worst <= 1.0 / T:
            return weights
    return None


MOBILITY_OFFSET = (0, 9, 23, 38)


def mobility_check(path):
    """Every man's mobility cell as this script counts it against the engine's
    trace, S426_mobility's `FEN<TAB>cell:coef ...` lines."""
    positions = men = differ = refused = 0
    shown = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            fen, _, cells = line.rstrip("\n").partition("\t")
            if not fen:
                continue
            positions += 1
            if cells == "REFUSED":
                refused += 1
                continue
            engine = sorted(tuple(int(x) for x in c.split(":")) for c in cells.split())
            mine = sorted((MOBILITY_OFFSET[kind - 1] + count, 1 if colour == 0 else -1)
                          for colour, kind, _, count in men_of(fen) if count is not None)
            men += len(mine)
            if engine != mine:
                differ += 1
                if len(shown) < 10:
                    shown.append("  %s\n    engine %s\n    script %s" % (fen, engine, mine))
    for item in shown:
        print(item)
    ok = positions > 0 and differ == 0 and refused == 0
    print("S426-MOBILITY positions %d men %d differ %d refused %d %s" % (
        positions, men, differ, refused, "agree" if ok else "DISAGREE"))
    return 0 if ok else 1


# ------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tree", default=None)
    ap.add_argument("--rev", default=None,
                    help="read src/ by `git show REV:` instead of the working tree")
    ap.add_argument("--check", action="store_true",
                    help="the tree alone: exit 1 unless phase_value and GAME_PHASE_MAX "
                         "are the derivation's and every copy agrees")
    ap.add_argument("--mobility-check", default=None, metavar="CELLS",
                    help="hold the mobility count to S426_mobility's output and exit")
    ap.add_argument("--positions", default=None)
    ap.add_argument("--stride", type=int, default=64)
    ap.add_argument("--header", action="append", default=[])
    ap.add_argument("--no-defaults", action="store_true")
    args = ap.parse_args()

    if args.mobility_check is not None:
        return mobility_check(args.mobility_check)

    root = args.tree or find_root()
    print("S426: the game-phase weights derived from the engine's own fitted values")
    try:
        head = subprocess.run(["git", "-C", root, "rev-parse", "--short=8", "HEAD"],
                              capture_output=True, text=True,
                              env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"),
                              check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", root, "status", "--porcelain", "--", "src"],
                               capture_output=True, text=True,
                               env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"),
                               check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        head, dirty = "unknown", ""
    print("tree       %s, HEAD %s%s" % (
        root, head, ", src/ modified in the working tree" if dirty and args.rev is None else ""))

    if args.rev is not None:
        print("source     src/ read at %s by git show" % args.rev)
    phase, units, reads, top = tree_phase(root, args.rev)
    tool_top = tool_phase_max(root, args.rev)
    print("phase      phase_value %s, men_in_phase_units %s (%s), GAME_PHASE_MAX %d, "
          "start sum %d, tools/error_profile.py's copy %s" % (
              fmt_w(phase), fmt_w(units),
              "reads phase_value" if reads else "its own literals", top, total(phase),
              tool_top))
    agree = phase == units and total(phase) == top and tool_top == top
    if not agree:
        print("FINDING    the sites, the total or the tool's copy disagree")
    if args.check:
        args.no_defaults, args.header = True, []
        args.positions = os.devnull
        print("check      the tree alone: no header, no positions, uniform means")

    inputs = [("tree", tables_from([read_src(root, "src/eval_tables.hpp", args.rev),
                                    read_src(root, "src/evaluation.cpp", args.rev)]))]
    specs = [] if args.no_defaults else [(n, os.path.join(root, p))
                                         for n, p in DEFAULT_HEADERS]
    specs += [tuple(h.split("=", 1)) for h in args.header]
    for name, path in specs:
        if os.path.isfile(path):
            inputs.append((name, tables_from([read(path)])))
            print("header     %-26s %s" % (name, path))
        else:
            print("header     %-26s MISSING %s, skipped" % (name, path))

    positions = args.positions or os.path.join(root, DEFAULT_POSITIONS)
    sample = occ = None
    if positions != os.devnull and os.path.isfile(positions):
        sample = load_sample(positions, args.stride)
        occ = occupancy(sample)
        bad = sum(1 for men, stored in sample
                  if min(phase_of(men, phase), top) != stored)
        print("positions  %s, sha256 %s" % (positions, sha256(positions)))
        print("           every %dth row: %d positions, %d men; stored phase against "
              "the tree's weights: %d disagree" % (
                  args.stride, len(sample), sum(len(m) for m, _ in sample), bad))
        print("           men by type: " + ", ".join(
            "%s %d" % (TYPES[k], sum(occ[0][k])) for k in range(6)))
    elif not args.check:
        print("positions  MISSING %s: the occupancy means are skipped" % positions)

    # -------------------------------------------------- the worth of a man
    print("\n== 1. A man's worth, the parts (centipawns; cell and mobility means)")
    for name, t in inputs:
        w = worths(t, occ)
        print("\n%s" % name)
        print("  %-7s %6s | %9s %9s %9s %9s | %9s %9s %9s %9s" % (
            "type", "define", "cell.u mg", "cell.u eg", "mob.u mg", "mob.u eg",
            "cell.o mg", "cell.o eg", "mob.o mg", "mob.o eg"))
        for kind in range(5):
            r = w[kind]
            o = lambda k: ("%9.1f" % r[k]) if r[k] is not None else "%9s" % "-"
            print("  %-7s %6d | %9.1f %9.1f %9.1f %9.1f | %s %s %s %s" % (
                TYPES[kind], r["pv"], r["cell_uni_mg"], r["cell_uni_eg"],
                r["mob_uni_mg"], r["mob_uni_eg"], o("cell_occ_mg"), o("cell_occ_eg"),
                o("mob_occ_mg"), o("mob_occ_eg")))
        print("  %-16s %s" % ("V", " ".join("%8s" % TYPES[k] for k in range(5))))
        for source, parts, _ in SOURCES:
            for half in (("mg",) if source == "P" else HALVES):
                vals = [value(w[k], parts, half) for k in range(5)]
                if None in vals:
                    continue
                label = source if source == "P" else "%s %s" % (source, half)
                print("  %-22s %s" % (label, " ".join("%8.1f" % v for v in vals)))

    # ------------------------------------------- every candidate, the tree
    print("\n== 2. Every candidate on the tree: ratios pawn..queen, weights, total,"
          " the ratio nearest a rounding boundary")
    t = inputs[0][1]
    w = worths(t, occ)
    print("  %-22s %-8s | %s | %-16s %5s | %s" % (
        "value", "scaling", "  pawn knight bishop   rook  queen", "weights", "total",
        "nearest boundary"))
    results = {}
    for source, parts, invariant in SOURCES:
        for half in (("mg",) if source == "P" else HALVES):
            vals = [value(w[k], parts, half) for k in range(5)]
            if None in vals:
                continue
            for scaling in SCALINGS:
                ratios, weights = derive(vals, scaling)
                label = source if source == "P" else "%s %s" % (source, half)
                if ratios is None or min(weights[1:5]) < 0:
                    print("  %-22s %-8s | %s" % (label, scaling,
                          "refused: a unit or a weight below zero (%s)" % (
                              " ".join("%.2f" % x for x in ratios) if ratios else
                              "unit <= 0")))
                    continue
                piece, gap = boundary(ratios)
                results[(source, half, scaling)] = weights
                print("  %-22s %-8s | %s | %-16s %5d | %s %.2f from x.5" % (
                    label, scaling, " ".join("%6.2f" % x for x in ratios),
                    fmt_w(weights), total(weights), piece, gap))
    print("  gauge-invariant: " + "; ".join("%s %s" % (s, i) for s, _, i in SOURCES))

    # ---------------------------------------------- stability over fits
    print("\n== 3. Stability: the same formulas on every header")
    picks = [("P", "mg", "u_minor"), ("P", "mg", "t24"),
             ("P+cell.uni", "mean", "u_minor"), ("P+cell.uni", "mean", "t24"),
             ("P+cell+mob.uni", "mean", "u_minor"), ("P+cell+mob.uni", "mean", "t24"),
             ("P+cell+mob.occ", "mg", "u_minor"), ("P+cell+mob.occ", "mg", "t24"),
             ("P+cell+mob.occ", "eg", "u_minor"), ("P+cell+mob.occ", "eg", "t24"),
             ("P+cell+mob.occ", "mean", "u_minor"), ("P+cell+mob.occ", "mean", "t24"),
             ("P+cell+mob.occ", "mean", "u_knight"), ("P+cell+mob.occ", "mean", "u_small")]
    for source, half, scaling in picks:
        label = source if source == "P" else "%s %s" % (source, half)
        print("\n  %s, %s" % (label, scaling))
        for name, tt in inputs:
            ww = worths(tt, occ)
            parts = dict((s, p) for s, p, _ in SOURCES)[source]
            vals = [value(ww[k], parts, half) for k in range(5)]
            if None in vals:
                print("    %-26s (needs the positions)" % name)
                continue
            ratios, weights = derive(vals, scaling)
            piece, gap = boundary(ratios)
            print("    %-26s ratios N %.3f B %.3f R %.3f Q %.3f (pawn %.3f) -> %-16s "
                  "total %3d, %s %.2f from x.5" % (
                      name, ratios[1], ratios[2], ratios[3], ratios[4], ratios[0],
                      fmt_w(weights), total(weights), piece, gap))

    # ------------------------------------------------ the resolution scan
    print("\n== 4. The resolution: P+cell+mob.occ mean (uniform if no positions), "
          "w = round(T x share), T = 12..64")
    source = "P+cell+mob.occ" if occ is not None else "P+cell+mob.uni"
    parts = dict((s, p) for s, p, _ in SOURCES)[source]
    shares = []
    for name, tt in inputs:
        ww = worths(tt, occ)
        vals = [value(ww[k], parts, "mean") for k in range(5)]
        start = 2 * (2 * vals[1] + 2 * vals[2] + 2 * vals[3] + vals[4])
        shares.append((name, [v / start for v in vals]))
    print("  share of the start's piece worth, a man of each type, by input:")
    for name, sh in shares:
        print("    %-26s pawn %.5f knight %.5f bishop %.5f rook %.5f queen %.5f" % (
            (name,) + tuple(sh)))
    print("  a T passes when, on every input, the rounded weights sum to T at the start"
          " (consistent), are one vector (same), and put every count of pieces up to the"
          " start's within one step, 1/T, of its exact share (all-counts max); nearest ="
          " the smallest distance of any ratio from x.5 over every input; sample = mean"
          " and max |phi - phi*| over the positions, the tree's shares")
    passed = []
    for T in range(12, 65):
        vectors, nearest, worst = [], 1.0, 0.0
        for name, sh in shares:
            ratios = [T * x for x in sh]
            weights = [0] + [half_up(ratios[k]) for k in PIECES] + [0]
            vectors.append(weights)
            nearest = min([nearest] + [abs(ratios[k] - math.floor(ratios[k]) - 0.5)
                                       for k in PIECES])
            errors = [weights[k] / total(weights) - sh[k] for k in PIECES]
            caps = (4, 4, 4, 2)
            worst = max(worst,
                        sum(max(e, 0.0) * c for e, c in zip(errors, caps)),
                        sum(max(-e, 0.0) * c for e, c in zip(errors, caps)))
        w0 = vectors[0]
        consistent = all(total(v) == T for v in vectors)
        same = all(v == w0 for v in vectors)
        ok = consistent and same and worst <= 1.0 / T
        if ok:
            passed.append(T)
        line = ("  T %2d  %-17s total %2d  consistent %-3s same %-3s nearest %.2f  "
                "all-counts max %.4f vs 1/T %.4f %s" % (
                    T, fmt_w(w0), total(w0), "yes" if consistent else "no",
                    "yes" if same else "no", nearest, worst, 1.0 / T,
                    "PASS" if ok else ""))
        if sample is not None:
            errs = []
            sh = shares[0][1]
            for men, _ in sample:
                star = min(sum(sh[kind] for _, kind, _, _ in men if 1 <= kind <= 4), 1.0)
                phi = min(phase_of(men, w0), total(w0)) / total(w0)
                errs.append(abs(phi - star))
            line += "  sample %.4f %.4f" % (sum(errs) / len(errs), max(errs))
        print(line)
    sh = shares[0][1]
    errors = [phase[k] / top - sh[k] for k in PIECES]
    worst = max(sum(max(e, 0.0) * c for e, c in zip(errors, (4, 4, 4, 2))),
                sum(max(-e, 0.0) * c for e, c in zip(errors, (4, 4, 4, 2))))
    line = "  the tree's %s / %d: all-counts max %.4f vs 1/T %.4f" % (
        fmt_w(phase), top, worst, 1.0 / top)
    if sample is not None:
        errs = []
        for men, _ in sample:
            star = min(sum(sh[kind] for _, kind, _, _ in men if 1 <= kind <= 4), 1.0)
            errs.append(abs(min(phase_of(men, phase), top) / top - star))
        line += ", sample %.4f %.4f" % (sum(errs) / len(errs), max(errs))
    print(line)
    print("  the smallest T that passes: %s" % (passed[0] if passed else "none"))
    print("  in minor units / k (k = 1..4), on every input: weights, the ratio nearest x.5,"
          " the pawn's ratio")
    for k in (1, 2, 3, 4):
        rows = []
        for name, sh in shares:
            unit = (sh[1] + sh[2]) / (2 * k)
            ratios = [x / unit for x in sh]
            weights = [0] + [half_up(ratios[j]) for j in PIECES] + [0]
            piece, gap = boundary(ratios)
            rows.append("%s %s %.2f pawn %.2f" % (fmt_w(weights), piece, gap, ratios[0]))
        print("    k %d: %s" % (k, " | ".join(rows)))

    # ------------------------------------------- the recommended derivation
    # S426's: V = define + (cell mg + cell eg) / 2 + (mobility mg +
    # mobility eg) / 2, occupancy means; share = V over the start's sum; T the
    # smallest total that passes section 4; w = round(T x share); pawn and king
    # 0 by the phase's definition, not by a value.
    sh = shares[0][1]
    T0 = passed[0] if passed else None
    print("\n== 5. RESULT, the recommended derivation (%s mean, smallest "
          "passing T)" % source)
    if T0 is None:
        print("  no T in 12..64 passes: no result")
        derived = None
    else:
        derived = [0] + [half_up(T0 * sh[k]) for k in PIECES] + [0]
        print("  shares N %.5f B %.5f R %.5f Q %.5f; T %d; T x share N %.3f B %.3f R %.3f "
              "Q %.3f" % (sh[1], sh[2], sh[3], sh[4], T0, T0 * sh[1], T0 * sh[2],
                          T0 * sh[3], T0 * sh[4]))
        print("  RESULT phase_value %s, GAME_PHASE_MAX %d (the tree: %s, %d)" % (
            fmt_w(derived), total(derived), fmt_w(phase), top))
    if occ is not None and derived is not None:
        # What --check reads, beside the recommended form.
        uniform = uniform_result(inputs[0][1])
        print("  the uniform form, which --check reads: %s" % (
            "%s, GAME_PHASE_MAX %d" % (fmt_w(uniform), total(uniform)) if uniform
            else "no T passes"))
        if uniform != derived:
            print("  FINDING    the uniform form and the occupancy form differ")
    status = 0
    if args.check:
        same = derived is not None and derived == phase and total(derived) == top
        print("  CHECK %s; %s" % (
            "the tree is the derivation" if same else "the tree differs from the derivation",
            "every copy agrees" if agree and reads else "a copy disagrees"))
        status = 0 if same and agree and reads else 1

    # ------------------------------------------------- the score change
    if sample is None:
        return status
    print("\n== 6. The score change at the tree's tables, the tree's phase to each "
          "distinct derived vector")
    print("  |psqt + mobility pair's mg - eg| on the sample, the swing the phase "
          "weighs: median %.0f, p90 %.0f, p99 %.0f, max %.0f" % tuple(
              quantile(swing_spread(t, sample), q) for q in (0.5, 0.9, 0.99, 1.0)))
    seen = {}
    for key, weights in results.items():
        seen.setdefault(tuple(weights), []).append(key)
    for weights, keys in sorted(seen.items(), key=lambda kv: -len(kv[1])):
        weights = list(weights)
        if weights == phase:
            print("\n  %s total %d: the tree's weights, %d of the candidates above" % (
                fmt_w(weights), total(weights), len(keys)))
            continue
        deltas, moved, by_band = score_change(t, sample, phase, weights)
        print("\n  %s total %d, %d of the candidates above (e.g. %s)" % (
            fmt_w(weights), total(weights), len(keys), " ".join(keys[0])))
        print("    phase fraction moved on %d of %d positions; |change| cp: mean %.1f, "
              "median %.1f, p90 %.1f, p99 %.1f, max %.1f; >= 10 cp %.1f %%, >= 25 cp "
              "%.1f %%" % (
                  moved, len(sample), sum(deltas) / len(deltas), quantile(deltas, 0.5),
                  quantile(deltas, 0.9), quantile(deltas, 0.99), deltas[-1],
                  100.0 * sum(d >= 10 for d in deltas) / len(deltas),
                  100.0 * sum(d >= 25 for d in deltas) / len(deltas)))
        width = band_width(top)
        print("    by the tree's phase band: " + ", ".join(
            "%d-%d: n %d mean %.1f p90 %.1f" % (
                width * b, top if b == 4 else width * b + width - 1, len(v),
                sum(v) / len(v), quantile(sorted(v), 0.9))
            for b, v in sorted(by_band.items())))
    return status


if __name__ == "__main__":
    sys.exit(main())
