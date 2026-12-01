#!/usr/bin/env python3
"""S126's phase 3: the readings of the guard's stop and of DEC-371 (5)'s stop.
Standard library only, plus adocs/data/S126_refit.py (its gain-by-game
jackknife, reused, never a second one), adocs/data/S122_screen.py (its
tools/margin_census --games reader) and adocs/data/S126_phase3_columns.py.

The unit of measurement is a zero-epoch score of a vector on a set: either
tools/margin_census --games (the fit's frozen copy, the one the guard stage
ran), or adocs/data/S126_phase3_rows.cpp's --rows file, whose per-row exact
scores this script squares at a chosen K into the same `index game rows sse`
form, so every gain below is S126_refit.py's gain_of() over two such files.

    S126_phase3.py census-check ROWS START_GAMES CAND_GAMES --k K
    S126_phase3.py games ROWS --k K --out-a FILE --out-b FILE [--select EXPR]
    S126_phase3.py gain NAME A_GAMES B_GAMES

CENSUS-CHECK holds a --rows file to tools/margin_census: the per-game sse of
both vectors at K must match the census's files to 1e-9 a game, so the rows
are the census's scores.

GAMES writes the two vectors' per-game sse at K, in margin_census's --games
form, over the rows --select keeps (a Python expression over `game ply phase
result sa sb` and the row's position class, default every row); a game with
no row kept is left out of both files alike.

GAIN is S126_refit.py's: d = (A sse - B sse) / rows, jackknifed by game.

    S126_phase3.py classes --set NAME=TSV [--set NAME=TSV ...]
                           --source BIT=TSV [--source BIT=TSV ...] --out DIR

CLASSES writes DIR/NAME.classes for each held-out set, one integer a row in
the TSV's row order (blank lines skipped, as tools/tuner_trace.hpp load()
skips them, so line i is the --rows file's line i): the OR of every BIT whose
source TSV holds the row's position (tools/corpus_split.py position(), the
FEN's first four fields, the one sample-prep excludes by), plus 64 when
another set named by --set holds it and 128 when it recurs in two games of
its own set. Every source is streamed, so only the sets sit in memory.

    S126_phase3.py counterfactuals --census BIN --start VECTOR --cand VECTOR
                   --support COLUMNS --margin M --out DIR
                   --set NAME=TSV:K [--set ...] [--fresh NAME,NAME]

COUNTERFACTUALS is question 2's reading. For each group of columns the rule
below names, the candidate with that group put back to the start's values is
written as a vector, scored by BIN (tools/margin_census, --games at --margin
and each set's K), and read against the candidate on every set: e = gain_of(
counterfactual, candidate), the group's move's worth, positive when the move
helps, jackknifed by game. The --fresh sets are also read pooled, their games
side by side. The rule, written before any counterfactual was scored:

  far mover   a free column with |candidate - start| >= 200 (the start is the
              k stage's zero-epoch vector, HEAD's constants);
  named       N1 queen mobility 25 to 27, both halves (26 and 27 tied to 25);
              N2 queen mobility 23, both halves; N3 rook mobility 14, both
              halves; N4 psqt_mg[king][7], vector column 332; N5 the curve's
              middlegame constant and queen attackers; N6 the curve's endgame
              queen attackers;
  by kind     F1 the far movers that are mobility cells, F2 table squares, F3
              the curve's inputs, F4 the rest; FA all of them;
  by size     T100 every free column moved by 100 or more, T50 by 50 or more;
  by support  S1000 and S5000: every free column whose design column is
              non-zero in fewer than 1000 (5000) training games (COLUMNS, the
              S126_phase3_rows --columns reading on the training rows at the
              start), S121's threshold and five times it;
  by value    W each piece's middlegame and endgame value -- material plus the
              mean of its live squares plus the mean of its mobility cells, a
              sum no held direction moves -- put back to the start's by one
              uniform shift of its mobility row (knight to queen) or of its
              live table squares (pawn), the candidate's shape kept: the tilt
              undone; M the five piece values alone put back.
  verdict     on the pooled fresh sets, |e| <= se: moved at flat gain; e < -se:
              the reset raises the fresh gain, fitting the training run;
              e > se: the move earns there. 1.645 se is printed beside it.

    S126_phase3.py scale ROWS [--name NAME]

SCALE reads what a candidate does to the evaluation's scale on one set, from a
--rows file (a the start, b the candidate): each vector's K on the set (the
tuner's ternary search, here over every row), the slope of b's score on a's by
phase bucket of four (phase 24 alone in the last), the spread of |score|, and
two gains, jackknifed by game: at each vector's own single K, and at each
vector's own K per phase bucket -- the calibration-free gain, which a vector
cannot earn by rescaling its phases against one K.

    S126_phase3.py populations --rows NAME=ROWS:K:CLASSES[:MASK[:PREP]] ...

POPULATIONS is question 1's reading: per set, the gain over every row, over
the rows on a position that recurs nowhere (CLASSES & MASK == 0, MASK the
bits naming the other sources and recurrence in its own set) and over the
rows on one that recurs, over the rows S122_screen.py sample-prep drops (CLASSES
& PREP, the bits of the corpus and the fixed set's views; 0 for the fixed set,
whose own views would name every row), then by game result and over the games reaching ply
390; and DEC-371 (1)'s condition 2 between the first set and each other, on
each population.

With --posthoc, groups added after the first table was read, labelled so, which
test DEC-371 (5)'s words literally: a middlegame cell and its endgame cell are
a pair; w is the pair's data weight, the middlegame column's share of the two
columns' summed |d(score)/d(parameter)| over the training rows (COLUMNS'
abs_sum), so net = w d_mg + (1 - w) d_eg is what the pair's move does on the
rows that read it; collapsing a pair puts both halves at start + net, keeping
that and removing the pair's moving apart. cos is the pair's cosine in the
loss's metric (COLUMNS' cross over the root of the two curvatures).
  C1          queen mobility 21 to 27, the pairs at cos 0.85 and over, each
              collapsed onto its row: (d_mg, d_eg) := (row median d_mg + q,
              row median d_eg + q), q chosen so net is kept: the cells' own
              moving apart beyond the whole row's removed, the row's kept;
  C2          the same for every pair at cos 0.8 or more whose apart move,
              d_mg - d_eg, differs from its row's median by 200 or more;
  C3          N1's pairs collapsed outright, both halves at start + net;
  C4          every pair with a half moved by 200 or more, collapsed outright.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from S126_refit import gain_of  # noqa: E402
from S122_screen import games_of  # noqa: E402

LN10_OVER_400 = 2.302585092994046 / 400.0


def sigmoid(score, k):
    return 1.0 / (1.0 + math.exp(-k * score * LN10_OVER_400))


def rows_of(path):
    """[(game, ply, phase, result, sa, sb)] of a S126_phase3_rows --rows file."""
    out = []
    with open(path, encoding="ascii") as source:
        for line in source:
            g, ply, phase, result, sa, sb = line.split()
            out.append((int(g), int(ply), int(phase), float(result), int(sa), int(sb)))
    return out


def per_game(rows, k, keep=None):
    """{game: [rows, sse_a, sse_b]} at K over the rows KEEP(i, row) keeps."""
    out = {}
    for i, (g, _ply, _phase, result, sa, sb) in enumerate(rows):
        if keep is not None and not keep(i, rows[i]):
            continue
        ea = result - sigmoid(sa, k)
        eb = result - sigmoid(sb, k)
        t = out.setdefault(g, [0, 0.0, 0.0])
        t[0] += 1
        t[1] += ea * ea
        t[2] += eb * eb
    return out


def write_games(tallies, path_a, path_b):
    """Two files in tools/margin_census --games' form, the games in order."""
    with open(path_a, "w") as fa, open(path_b, "w") as fb:
        fa.write("# index game rows sse (S126_phase3.py, vector a)\n")
        fb.write("# index game rows sse (S126_phase3.py, vector b)\n")
        for index, g in enumerate(sorted(tallies)):
            n, sa, sb = tallies[g]
            fa.write(f"{index} {g} {n} {sa:.12g}\n")
            fb.write(f"{index} {g} {n} {sb:.12g}\n")


def gain_line(name, path_a, path_b):
    d, se, games, rows = gain_of(path_a, path_b)
    return f"gain {name} {d:+.8f} {se:.8f} {games} {rows}"


def census_check(args):
    rows = rows_of(args.rows)
    tallies = per_game(rows, args.k)
    worst = 0.0
    for which, path in ((1, args.start), (2, args.candidate)):
        census = games_of(path)
        if len(census) != len(tallies):
            print(f"census-check: {path} holds {len(census)} games, the rows {len(tallies)}")
            return 1
        for (index, _game, n, sse), g in zip(census, sorted(tallies)):
            mine = tallies[g]
            if mine[0] != n:
                print(f"census-check: game {index} has {n} rows in {path}, {mine[0]} here")
                return 1
            worst = max(worst, abs(mine[which] - sse))
    ok = worst < 1e-9
    print(f"census-check: {len(tallies)} games, {len(rows)} rows, the largest per-game sse "
          f"difference from tools/margin_census {worst:.3g}: {'pass' if ok else 'FAIL'}")
    return 0 if ok else 1


def games_cmd(args):
    rows = rows_of(args.rows)
    keep = None
    if args.select:
        code = compile(args.select, "<select>", "eval")
        keep = lambda i, r: eval(code, {}, {"game": r[0], "ply": r[1], "phase": r[2],  # noqa: E731
                                            "result": r[3], "sa": r[4], "sb": r[5]})
    write_games(per_game(rows, args.k, keep), args.out_a, args.out_b)
    return 0


def gain_cmd(args):
    print(gain_line(args.name, args.a, args.b))
    return 0


def positions_of(path):
    """[(position, game)] in row order: the FEN's first four fields, the game a
    run of one id at a rising ply."""
    out = []
    last = None
    game = -1
    with open(path, "rb") as source:
        for line in source:
            if not line.strip():
                continue
            fields = line.rstrip(b"\n").split(b"\t")
            key = b" ".join(fields[0].split(b" ")[:4])
            gid, ply = int(fields[4]), int(fields[5])
            if last is None or gid != last[0] or ply <= last[1]:
                game += 1
            last = (gid, ply)
            out.append((key, game))
    return out


def classes_cmd(args):
    sets = {}
    for item in args.set:
        name, path = item.split("=", 1)
        sets[name] = positions_of(path)
    index = {name: {} for name in sets}  # position -> bits
    for name, rows in sets.items():
        games_at = {}
        for key, game in rows:
            games_at.setdefault(key, set()).add(game)
        for key, gs in games_at.items():
            index[name][key] = 128 if len(gs) > 1 else 0
    for name in sets:
        for other in sets:
            if other != name:
                for key in index[name]:
                    if key in index[other]:
                        index[name][key] |= 64
    for item in args.source:
        bit, path = item.split("=", 1)
        bit = int(bit)
        seen = 0
        with open(path, "rb") as source:
            for line in source:
                if not line.strip():
                    continue
                seen += 1
                key = b" ".join(line.split(b"\t", 1)[0].split(b" ")[:4])
                for name in sets:
                    v = index[name].get(key)
                    if v is not None:
                        index[name][key] = v | bit
        print(f"classes: source bit {bit} {path}, {seen} rows streamed")
    os.makedirs(args.out, exist_ok=True)
    for name, rows in sets.items():
        with open(os.path.join(args.out, f"{name}.classes"), "w") as out:
            for key, _game in rows:
                out.write(f"{index[name][key]}\n")
        print(f"classes: {name}, {len(rows)} rows")
    return 0


def support_of(path):
    """{column: (rows, games, abs_sum, curvature, grad_a, grad_b)} of a --columns file."""
    out = {}
    for line in open(path, encoding="ascii"):
        if line.startswith("#"):
            continue
        f = line.split()
        out[int(f[0])] = (int(f[1]), int(f[2]), float(f[3]), float(f[4]), float(f[5]), float(f[6]),
                          int(f[7]) if len(f) > 7 else -1, float(f[8]) if len(f) > 8 else 0.0)
    return out


def free_columns():
    """The columns DEC-371 (2) and DEC-376 (1) free, by S126_refit.py's GROUPS."""
    from S126_refit import GROUPS
    from S126_phase3_columns import COLUMNS, INDEX
    width = {}
    for name, _cell in COLUMNS:
        width[name] = width.get(name, 0) + 1
    out = []
    for _group, members, free in GROUPS:
        if not free:
            continue
        for name, cells in members:
            out += [INDEX[(name, c)] for c in (range(width[name]) if cells is None else cells)]
    return sorted(out)


def value_shift(start, cand):
    """W: the candidate with every piece's two values put back to the start's."""
    from S126_phase3_columns import INDEX, MOBILITY_PIECES, PIECES
    out = list(cand)
    for t, piece in enumerate(PIECES):
        for half in ("mg", "eg"):
            squares = [INDEX[(f"psqt_{half}", t * 64 + s)] for s in range(64)]
            if t == 0:
                squares = squares[8:56]
            cells = []
            if t >= 1:
                name, width = MOBILITY_PIECES[t - 1]
                cells = [INDEX[(f"mobility_{name}_{half}", i)] for i in range(width)]
            m = INDEX[(piece, 0)]

            def value(v):
                return (v[m] + sum(v[i] for i in squares) / len(squares) +
                        (sum(v[i] for i in cells) / len(cells) if cells else 0.0))
            delta = value(cand) - value(start)
            for i in (cells or squares):
                out[i] = cand[i] - delta
    return [int(round(v)) for v in out]


def groups_of(start, cand, support):
    """The rule's groups, {name: [columns]}, plus W's and M's vectors."""
    from S126_phase3_columns import COLUMNS, INDEX, label
    free = free_columns()
    moved = {i: cand[i] - start[i] for i in free}

    def both(name, cells):
        return [INDEX[(f"{name}_{h}", c)] for h in ("mg", "eg") for c in cells]
    g = {
        "N1 queen mobility 25-27": both("mobility_queen", [25, 26, 27]),
        "N2 queen mobility 23": both("mobility_queen", [23]),
        "N3 rook mobility 14": both("mobility_rook", [14]),
        "N4 psqt_mg[king][7]": [332],
        "N5 curve mg constant, queen attackers": [INDEX[("ks_curve_mg", 0)], INDEX[("ks_curve_mg", 4)]],
        "N6 curve eg queen attackers": [INDEX[("ks_curve_eg", 4)]],
    }
    far = [i for i in free if abs(moved[i]) >= 200]
    kind = {"F1 far mobility cells": [], "F2 far table squares": [], "F3 far curve inputs": [],
            "F4 far, the rest": []}
    for i in far:
        name = COLUMNS[i][0]
        key = ("F1 far mobility cells" if name.startswith("mobility_") else
               "F2 far table squares" if name.startswith("psqt_") else
               "F3 far curve inputs" if name.startswith("ks_curve_") else "F4 far, the rest")
        kind[key].append(i)
    g.update(kind)
    g["FA all far movers"] = far
    g["T100 moved >= 100"] = [i for i in free if abs(moved[i]) >= 100]
    g["T50 moved >= 50"] = [i for i in free if abs(moved[i]) >= 50]
    g["S1000 support < 1000 games"] = [i for i in free if 0 < support[i][1] < 1000]
    g["S5000 support < 5000 games"] = [i for i in free if 0 < support[i][1] < 5000]
    vectors = {}
    for name, cols in g.items():
        v = list(cand)
        for i in cols:
            v[i] = start[i]
        vectors[name] = v
    vectors["W piece values per phase back"] = value_shift(start, cand)
    m = list(cand)
    for p in ("PAWN", "KNIGHT", "BISHOP", "ROOK", "QUEEN"):
        m[INDEX[(p, 0)]] = start[INDEX[(p, 0)]]
    vectors["M material back"] = m
    g["W piece values per phase back"] = [i for i in range(len(cand)) if vectors["W piece values per phase back"][i] != cand[i]]
    g["M material back"] = [INDEX[(p, 0)] for p in ("PAWN", "KNIGHT", "BISHOP", "ROOK", "QUEEN")]
    return g, vectors, label


def pair_table(start, cand, support):
    """[(mg, eg, cos, w, row_mg, row_eg)] for every middlegame cell and its
    endgame cell, the row medians over the cell's mobility row or table half."""
    from S126_phase3_columns import COLUMNS
    rows = {}
    for i, (name, cell) in enumerate(COLUMNS):
        if name.startswith("mobility_"):
            key = name
        elif name.startswith("psqt_"):
            if name.startswith("psqt") and cell // 64 == 0 and not 8 <= cell % 64 < 56:
                continue
            key = (name, cell // 64)
        else:
            continue
        rows.setdefault(key, []).append(cand[i] - start[i])

    def median(v):
        v = sorted(v)
        return v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2
    out = []
    for i, (name, cell) in enumerate(COLUMNS):
        j = support[i][6]
        if j <= i:
            continue
        ci, cj = support[i], support[j]
        cos = ci[7] / math.sqrt(ci[3] * cj[3]) if ci[3] > 0 and cj[3] > 0 else float("nan")
        w = ci[2] / (ci[2] + cj[2]) if ci[2] + cj[2] > 0 else 0.5
        if name.startswith("mobility_"):
            rm, re_ = median(rows[name]), median(rows[name[:-3] + "_eg"])
        elif name.startswith("psqt_") and (name, cell // 64) in rows:
            rm, re_ = median(rows[(name, cell // 64)]), median(rows[("psqt_eg", cell // 64)])
        else:
            rm, re_ = 0.0, 0.0
        out.append((i, j, cos, w, rm, re_))
    return out


def collapsed(start, cand, pairs, onto_row):
    v = list(cand)
    for i, j, _cos, w, rm, re_ in pairs:
        di, dj = cand[i] - start[i], cand[j] - start[j]
        net = w * di + (1 - w) * dj
        if onto_row:
            q = net - (w * rm + (1 - w) * re_)
            v[i], v[j] = start[i] + rm + q, start[j] + re_ + q
        else:
            v[i], v[j] = start[i] + net, start[j] + net
    return [int(round(x)) for x in v]


def posthoc_groups(start, cand, support):
    from S126_phase3_columns import INDEX
    table = pair_table(start, cand, support)
    queen = [INDEX[("mobility_queen_mg", c)] for c in range(21, 28)]
    c1 = [t for t in table if t[0] in queen and t[2] >= 0.85]
    c2 = [t for t in table if t[2] >= 0.8 and
          abs((cand[t[0]] - start[t[0]]) - (cand[t[1]] - start[t[1]]) - (t[4] - t[5])) >= 200]
    n1 = [INDEX[("mobility_queen_mg", c)] for c in (25, 26, 27)]
    c3 = [t for t in table if t[0] in n1]
    c4 = [t for t in table if max(abs(cand[t[0]] - start[t[0]]), abs(cand[t[1]] - start[t[1]])) >= 200]
    out = {}
    for name, pairs, row in (("C1 queen 21-27 pairs onto their row (post hoc)", c1, True),
                             ("C2 near-collinear pairs apart from their row (post hoc)", c2, True),
                             ("C3 N1's pairs collapsed (post hoc)", c3, False),
                             ("C4 every far pair collapsed (post hoc)", c4, False)):
        out[name] = (pairs, collapsed(start, cand, pairs, row))
    return out


def pooled(paths, out_path):
    """Several sets' --games files side by side, renumbered, as one file."""
    n = 0
    with open(out_path, "w") as out:
        out.write("# index game rows sse (S126_phase3.py, pooled)\n")
        for path in paths:
            for (_index, game, rows, sse) in games_of(path):
                out.write(f"{n} {game} {rows} {sse!r}\n")
                n += 1


def counterfactuals(args):
    import subprocess
    from S126_phase3_columns import read_vector, write_vector
    head, start = read_vector(args.start)
    _h, cand = read_vector(args.cand)
    support = support_of(args.support)
    groups, vectors, label = groups_of(start, cand, support)
    if args.posthoc:
        groups, vectors = {}, {}
        for name, (pairs, vec) in posthoc_groups(start, cand, support).items():
            groups[name] = [c for t in pairs for c in t[:2]]
            vectors[name] = vec
            print(f"posthoc {name}: " + "; ".join(
                f"{label(t[0])} cos {t[2]:.3f} w {t[3]:.3f} {cand[t[0]] - start[t[0]]:+d}/{cand[t[1]] - start[t[1]]:+d} -> "
                f"{vec[t[0]] - start[t[0]]:+d}/{vec[t[1]] - start[t[1]]:+d}" for t in pairs[:8])
                + (f"; and {len(pairs) - 8} more" if len(pairs) > 8 else ""))
    os.makedirs(args.out, exist_ok=True)
    sets = []
    for item in args.set:
        name, rest = item.split("=", 1)
        path, k = rest.rsplit(":", 1)
        sets.append((name, path, k))
    fresh = [f for f in args.fresh.split(",") if f]

    def census(vector, tag, name, path, k):
        out = os.path.join(args.out, f"{tag}.{name}.games")
        if not os.path.exists(out):
            subprocess.run([args.census, "--data", path, "--vector", vector, "--k", k,
                            "--loss-margin", str(args.margin), "--games", out, "--threads", "12"],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out

    base = {name: census(args.cand, "candidate", name, path, k) for name, path, k in sets}
    start_games = {name: census(args.start, "start", name, path, k) for name, path, k in sets}
    print(f"counterfactuals: start {args.start}, candidate {args.cand}, margin {args.margin}")
    for name, path, k in sets:
        print(f"set {name}: {path} at K {k}; {gain_line('candidate-over-start', start_games[name], base[name])}")
    if fresh:
        pooled([start_games[f] for f in fresh], os.path.join(args.out, "start.fresh.games"))
        pooled([base[f] for f in fresh], os.path.join(args.out, "candidate.fresh.games"))
        print(f"set fresh ({'+'.join(fresh)} pooled): "
              f"{gain_line('candidate-over-start', os.path.join(args.out, 'start.fresh.games'), os.path.join(args.out, 'candidate.fresh.games'))}")
    wanted = [g for g in args.groups.split(",") if g]
    for gname, cols in groups.items():
        if wanted and gname.split()[0] not in wanted:
            continue
        tag = "cf_" + gname.split()[0]
        vpath = os.path.join(args.out, f"{tag}.vector")
        write_vector(vpath, head, vectors[gname], gname)
        dsum = sum(abs(cand[i] - start[i]) for i in cols)
        print(f"\ngroup {gname}: {len(cols)} columns, sum |move| {dsum}, the largest "
              + ", ".join(f"{label(i)} {start[i]}->{cand[i]}" for i in sorted(cols, key=lambda i: -abs(cand[i] - start[i]))[:4]))
        effects = {}
        for name, path, k in sets:
            cf = census(vpath, tag, name, path, k)
            d, se, games, rows = gain_of(cf, base[name])
            effects[name] = (d, se)
            print(f"   {name:8s} e {d:+.8f} +/- {se:.8f}  ({d / se if se > 0 else 0:+.2f} errors)")
        if fresh:
            pooled([os.path.join(args.out, f"{tag}.{f}.games") for f in fresh], os.path.join(args.out, f"{tag}.fresh.games"))
            d, se, games, rows = gain_of(os.path.join(args.out, f"{tag}.fresh.games"), os.path.join(args.out, "candidate.fresh.games"))
            verdict = ("moved at flat gain" if abs(d) <= se else
                       "fitting the training run (the reset raises the fresh gain)" if d < 0 else
                       "earns on the fresh samples")
            sig = "past 1.645 errors" if abs(d) > 1.645 * se else "inside 1.645 errors"
            print(f"   fresh    e {d:+.8f} +/- {se:.8f}  ({d / se if se > 0 else 0:+.2f} errors): {verdict}; {sig}")
    return 0


def _mse(hist, k):
    s = 0.0
    n = 0
    for (score, res), c in hist.items():
        e = res - sigmoid(score, k)
        s += c * e * e
        n += c
    return s / n if n else 0.0


def fit_k_hist(hist, lo=0.2, hi=3.0):
    """The K minimising the mean squared error, ternary search as tools/tuner's fit_k."""
    for _ in range(60):
        m1 = lo + (hi - lo) / 3
        m2 = hi - (hi - lo) / 3
        if _mse(hist, m1) < _mse(hist, m2):
            hi = m2
        else:
            lo = m1
    return (lo + hi) / 2


def bucket(phase):
    return min(phase // 4, 6)


def scale_cmd(args):
    import collections
    rows = rows_of(args.rows)
    name = args.name or os.path.basename(args.rows)
    whole = [collections.Counter(), collections.Counter()]
    parts = [[collections.Counter() for _ in range(7)] for _ in range(2)]
    slope = [[0, 0.0, 0.0] for _ in range(7)]
    for _g, _ply, phase, result, sa, sb in rows:
        b = bucket(phase)
        whole[0][(sa, result)] += 1
        whole[1][(sb, result)] += 1
        parts[0][b][(sa, result)] += 1
        parts[1][b][(sb, result)] += 1
        slope[b][0] += 1
        slope[b][1] += sa * sb
        slope[b][2] += sa * sa
    k1 = [fit_k_hist(whole[0]), fit_k_hist(whole[1])]
    kp = [[fit_k_hist(h) for h in parts[v]] for v in (0, 1)]
    print(f"scale {name}: {len(rows)} rows; K on the set: start {k1[0]:.4f}, candidate {k1[1]:.4f}, "
          f"ratio start/candidate {k1[0] / k1[1]:.4f}")
    labels = [f"{4 * b}-{4 * b + 3}" if b < 6 else "24" for b in range(7)]
    print("   phase bucket          " + " ".join(f"{x:>7s}" for x in labels))
    print("   rows share            " + " ".join(f"{t[0] / len(rows):7.3f}" for t in slope))
    print("   slope cand on start   " + " ".join(f"{t[1] / t[2]:7.3f}" if t[2] else "      -" for t in slope))
    print("   K per bucket, start   " + " ".join(f"{k:7.3f}" for k in kp[0]))
    print("   K per bucket, cand    " + " ".join(f"{k:7.3f}" for k in kp[1]))
    for v, tag in ((4, "start"), (5, "candidate")):
        a = sorted(abs(r[v]) for r in rows)
        q = lambda p: a[int(p * (len(a) - 1))]  # noqa: E731
        print(f"   |score| {tag:9s} mean {sum(a) / len(a):6.1f}, median {q(0.5)}, p90 {q(0.9)}, p99 {q(0.99)}")
    import tempfile
    tmp = tempfile.mkdtemp(prefix="s126_phase3_scale_")
    for tag, ka, kb in (("own single K", [k1[0]] * 7, [k1[1]] * 7), ("own K per phase bucket", kp[0], kp[1])):
        tallies = {}
        for g, _ply, phase, result, sa, sb in rows:
            b = bucket(phase)
            ea = result - sigmoid(sa, ka[b])
            eb = result - sigmoid(sb, kb[b])
            t = tallies.setdefault(g, [0, 0.0, 0.0])
            t[0] += 1
            t[1] += ea * ea
            t[2] += eb * eb
        pa, pb = os.path.join(tmp, "a"), os.path.join(tmp, "b")
        write_games(tallies, pa, pb)
        print(f"   {gain_line(name + ', each vector at its ' + tag.replace(' ', '_'), pa, pb)}")
    return 0


def populations_cmd(args):
    import tempfile
    tmp = tempfile.mkdtemp(prefix="s126_phase3_pop_")
    sets = []
    for item in args.rows:
        name, rest = item.split("=", 1)
        fields = rest.split(":")
        rows = rows_of(fields[0])
        k = float(fields[1])
        classes = [int(x) for x in open(fields[2])]
        mask = int(fields[3]) if len(fields) > 3 else 0xFFFF
        prep = int(fields[4]) if len(fields) > 4 else 0
        if len(classes) != len(rows):
            raise SystemExit(f"refused: {fields[2]} has {len(classes)} lines, {fields[0]} {len(rows)} rows")
        sets.append((name, rows, k, classes, mask, prep))

    def read(rows, k, keep):
        tallies = per_game(rows, k, keep)
        pa, pb = os.path.join(tmp, "a"), os.path.join(tmp, "b")
        write_games(tallies, pa, pb)
        return gain_of(pa, pb)

    pops = (("every row", lambda c, m, r: True),
            ("rows not on a training position", lambda c, m, r: not c & 1),
            ("rows on a position that recurs nowhere", lambda c, m, r: not c & m),
            ("rows on a position that recurs", lambda c, m, r: bool(c & m)))
    for pop, f in pops:
        print(f"population: {pop}")
        got = {}
        for name, rows, k, classes, mask, _prep in sets:
            n = sum(1 for i, r in enumerate(rows) if f(classes[i], mask, r))
            d, se, games, nrows = read(rows, k, lambda i, r, f=f, c=classes, m=mask: f(c[i], m, r))
            got[name] = (d, se)
            print(f"   {name:10s} d {d:+.8f} +/- {se:.8f} at K {k}, {games} games, {nrows} rows "
                  f"({n / len(rows):.4f} of the set)")
        first = sets[0][0]
        for name, *_ in sets[1:]:
            d, s = got[name]
            d0, s0 = got[first]
            spread = math.sqrt(s * s + s0 * s0)
            print(f"   condition 2's form, {name} against {first}: |{d:+.8f} - {d0:+.8f}| = {abs(d - d0):.8f}"
                  f" against 2.58 x {spread:.8f} = {2.58 * spread:.8f}: "
                  f"{'pass' if abs(d - d0) <= 2.58 * spread else 'fail'} ({abs(d - d0) / spread:.2f} errors)")
    print("population: rows S122_screen.py sample-prep drops, and the rows it keeps")
    for name, rows, k, classes, mask, prep in sets:
        if not prep:
            print(f"   {name:10s} none: no exclusion of its own")
            continue
        for tag, keep in (("dropped", True), ("kept", False)):
            d, se, games, nrows = read(rows, k, lambda i, r, c=classes, p=prep, keep=keep: bool(c[i] & p) == keep)
            print(f"   {name:10s} {tag:7s} d {d:+.8f} +/- {se:.8f}, {nrows} rows")
        left = sum(1 for c in classes if (c & mask) and not c & prep)
        kept = sum(1 for c in classes if not c & prep)
        print(f"   {name:10s} recurring rows it keeps: {left} of {kept} ({left / kept:.4f})")
    print("by game result and length, every row")
    for name, rows, k, classes, mask, _prep in sets:
        span = {}
        for r in rows:
            span[r[0]] = max(span.get(r[0], 0), r[1])
        games = {}
        for r in rows:
            games.setdefault(r[0], r[3])
        n = len(games)
        res = {v: sum(1 for x in games.values() if x == v) for v in (1.0, 0.5, 0.0)}
        long_ = {g for g, p in span.items() if p >= 390}
        print(f"   {name}: {n} games, White won {res[1.0]} ({res[1.0] / n:.3f}), drawn {res[0.5]} "
              f"({res[0.5] / n:.3f}), Black won {res[0.0]} ({res[0.0] / n:.3f}); {len(rows) / n:.1f} rows a game; "
              f"{len(long_)} games reach ply 390")
        for tag, val in (("White won", 1.0), ("drawn", 0.5), ("Black won", 0.0)):
            d, se, g, nr = read(rows, k, lambda i, r, val=val: r[3] == val)
            print(f"      {tag:9s} games: {nr} rows, d {d:+.6f} +/- {se:.6f}")
        d, se, g, nr = read(rows, k, lambda i, r: r[0] in long_)
        print(f"      games reaching ply 390: {nr} rows, d {d:+.6f} +/- {se:.6f}")
        rec = [r for i, r in enumerate(rows) if classes[i] & mask]
        if rec:
            draws = sum(1 for r in rec if r[3] == 0.5) / len(rec)
            low = sum(1 for r in rec if r[2] < 8) / len(rec)
            ma = sum(abs(r[4]) for r in rec) / len(rec)
            mb = sum(abs(r[5]) for r in rec) / len(rec)
            print(f"      recurring rows: {len(rec)}, phase under 8 {low:.3f}, from drawn games {draws:.3f}, "
                  f"mean |score| start {ma:.0f}, candidate {mb:.0f}")
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description="S126's phase 3 readings.")
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("census-check")
    c.add_argument("rows")
    c.add_argument("start")
    c.add_argument("candidate")
    c.add_argument("--k", type=float, required=True)
    c = sub.add_parser("games")
    c.add_argument("rows")
    c.add_argument("--k", type=float, required=True)
    c.add_argument("--out-a", required=True)
    c.add_argument("--out-b", required=True)
    c.add_argument("--select", default="")
    c = sub.add_parser("gain")
    c.add_argument("name")
    c.add_argument("a")
    c.add_argument("b")
    c = sub.add_parser("classes")
    c.add_argument("--set", action="append", required=True)
    c.add_argument("--source", action="append", default=[])
    c.add_argument("--out", required=True)
    c = sub.add_parser("counterfactuals")
    c.add_argument("--census", required=True)
    c.add_argument("--start", required=True)
    c.add_argument("--cand", required=True)
    c.add_argument("--support", required=True)
    c.add_argument("--margin", type=int, required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--set", action="append", required=True)
    c.add_argument("--fresh", default="")
    c.add_argument("--posthoc", action="store_true")
    c.add_argument("--groups", default="", help="only these groups, by their first word")
    c = sub.add_parser("scale")
    c.add_argument("rows")
    c.add_argument("--name", default="")
    c = sub.add_parser("populations")
    c.add_argument("--rows", action="append", required=True)
    args = parser.parse_args(argv)
    return {"census-check": census_check, "games": games_cmd, "gain": gain_cmd,
            "classes": classes_cmd, "counterfactuals": counterfactuals, "scale": scale_cmd,
            "populations": populations_cmd}[args.command](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
