#!/usr/bin/env python3
"""S126's labels on DEC-381 (4)'s filter branch, phase 5's option L2, in DEC-373's form:
every game whose result rule H would change leaves every fit and every reading, whole.
Each set is written as a NEW file; S122's, S083's and DEC-373's files are read and never
written. Standard library only.

    python3 adocs/data/S126_l2_filter.py --base DEC373_FILTER.txt --prepared PREPARED.txt
        --games GAMES.tsv --pool-games POOL.games --side SIDE_QS_INSIDE.tsv
        --side-games-tsv SIDE_GAMES.tsv --side-games SIDE.games --out DIR

THE RULE, written in the step file before it was applied to anything (phase 5, item 5,
"The rule, for L2"): for each game, from its rows (the root view where it exists, else
the qs view), rule H exactly as adocs/data/S126_phase5.py's header has it, under its
reading policy `hold`; **a game leaves when H's result differs from its recorded result;
every row of it leaves, before and after H's event; no row of a kept game is touched.**
H's result is read, never computed here: from S126_phase5.py `games` files, its column
`h_hold` (`-` for no event, the recorded result then standing) against its column
`result`, which must be the games file's. POOL.games is that pass over S122's root view
(`--view root --order s331`, every one of the 150000 games, so the training games and the
fixed set's 12000 alike); SIDE.games over S122's side sample's qs view (`--view qs
--order s331`, its 12000 games).

THE SETS, each less H's games, each a new file in DIR:
  corpus.tsv     DEC-373's training corpus (BASE names it and its sha256): the fits'
                 training rows (DEC-381 (4));
  fixed_qs.tsv   the fixed set's qs view (PREPARED names it and its sha256), less H's
                 games: the view the coordinator's ruling r3 has early stopping read; the
                 fixed file itself is not touched (DEC-373 (3), DEC-381 (4)), and its own
                 figure is read beside, deciding nothing;
  side_qs_inside.tsv  S122's side sample's rows inside the recipe's band (its
                 qs_inside.tsv, held to its .done), less H's games: the population the
                 selection reads (DEC-380 (4) under DEC-381 (4)), before sample-prep takes
                 out the rows on a training position.

THE COUNTS, recorded by phase 5 before this filter was written (the step file's item 1
table and "On the rows a fit reads"; adocs/data/S126_phase5_games.txt), refused if they
do not reproduce, so a wrong input cannot pass for the rule: the pool 5523 of 150000
games; the training corpus 4902 of its 137618 games, 225439 of its 6290136 rows; the
fixed set 452 of its 12000 games, 100687 of its 1384182 rows; the side sample 432 of its
12000 games, 97360 rows of its qs_inside.tsv.

Writes, each by way of a .tmp renamed last, DIR/corpus.tsv, DIR/fixed_qs.tsv,
DIR/side_qs_inside.tsv; DIR/ids.tsv (one line a game H scores differently, every set:
`set game recorded h_hold h_ply kind rows_removed`); copies of the two games files as read
(DIR/pool.games, DIR/side.games); and DIR/filter.txt, the record: every input and output
with its sha256, rows and games before and after, by set. `after`, `holdout` and `side`
are the lines adocs/data/S126_refit.sh reads. Refuses a DIR holding any output. Exit 0
with the record printed, or exit 1 after a `refused:` line.
"""
import argparse
import hashlib
import os
import shutil
import sys

WANT = {
    "pool": (5523, 150000),
    "corpus": (4902, 137618, 225439, 6290136),
    "fixed": (452, 12000, 100687, 1384182),
    "side": (432, 12000, 97360),
}


class Refused(Exception):
    pass


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_base(path):
    """DEC-373's record: its `after` line, `after <corpus>: <rows> rows, <games> games,
    sha256 <hex>`."""
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            words = line.split()
            if words and words[0] == "after":
                corpus = words[1].rstrip(":")
                return corpus, int(words[2]), int(words[4]), words[-1]
    raise Refused(f"{path} has no `after` line")


def read_prepared(path):
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    if "S122-PREPARED" not in lines:
        raise Refused(f"{path} has no S122-PREPARED stamp")
    for line in lines:
        words = line.split()
        if len(words) == 4 and words[0] == "view" and words[1] == "qs":
            return words[2], words[3]
    raise Refused(f"{path} names no qs view")


def read_games_tsv(path):
    """`game result first_ply recurred_ply end_ply` -> {game: result}."""
    out = {}
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            fields = line.split()
            if len(fields) != 5:
                raise Refused(f"{path} line {number}: {len(fields)} fields, not 5")
            game = int(fields[0])
            if game in out:
                raise Refused(f"{path}: game {game} twice")
            out[game] = float(fields[1])
    return out


def read_h(path, results):
    """{game: (recorded, h_hold, h_ply, kind)} for the games H scores differently, from an
    S126_phase5.py games file, every game of `results` in it once with its result."""
    leave = {}
    seen = set()
    with open(path, encoding="ascii") as handle:
        head = handle.readline()
        if not head.startswith("# "):
            raise Refused(f"{path} has no header line")
        header = head[2:].split()
        try:
            ig, ir, ih, ip, ik = (header.index(n) for n in ("game", "result", "h_hold", "h_hold_ply", "h_hold_kind"))
        except ValueError:
            raise Refused(f"{path}'s header names no game, result, h_hold, h_hold_ply and h_hold_kind")
        for line in handle:
            v = line.rstrip("\n").split("\t")
            game = int(v[ig])
            if game in seen:
                raise Refused(f"{path}: game {game} twice")
            seen.add(game)
            if game not in results:
                raise Refused(f"{path}: game {game} is not in the games file")
            recorded = float(v[ir])
            if recorded != results[game]:
                raise Refused(f"{path}: game {game} reads {recorded}, the games file {results[game]}")
            if v[ih] != "-" and float(v[ih]) != recorded:
                leave[game] = (recorded, float(v[ih]), int(v[ip]), v[ik])
    if seen != set(results):
        raise Refused(f"{path} holds {len(seen)} games, the games file {len(results)}")
    return leave


def filter_rows(source, sink, leave):
    """Copy SOURCE's rows to SINK.tmp but those of `leave`'s games; rename last.
    (rows in, rows out, games in, games out, {game: rows removed})."""
    removed = {}
    rows_in = rows_out = 0
    games_in = set()
    games_out = set()
    with open(source, encoding="utf-8") as src, open(sink + ".tmp", "w", encoding="utf-8") as out:
        for line in src:
            fields = line.split("\t", 6)
            if len(fields) != 7:
                raise Refused(f"{source}: a row without seven fields")
            game = int(fields[4])
            rows_in += 1
            games_in.add(game)
            if game in leave:
                removed[game] = removed.get(game, 0) + 1
                continue
            out.write(line)
            rows_out += 1
            games_out.add(game)
    os.replace(sink + ".tmp", sink)
    return rows_in, rows_out, len(games_in), len(games_out), removed


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("base", "prepared", "games", "pool-games", "side", "side-games-tsv", "side-games", "out"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()

    outs = {name: os.path.join(args.out, name) for name in
            ("corpus.tsv", "fixed_qs.tsv", "side_qs_inside.tsv", "ids.tsv", "pool.games", "side.games",
             "filter.txt")}
    for path in list(outs.values()) + [outs[n] + ".tmp" for n in ("corpus.tsv", "fixed_qs.tsv",
                                                                  "side_qs_inside.tsv")]:
        if os.path.exists(path):
            raise Refused(f"{path} exists: a filtered set is never written over")

    base, base_rows, base_games, base_sha = read_base(args.base)
    if sha256_of(base) != base_sha:
        raise Refused(f"{base} is not the corpus {args.base} records")
    fixed, fixed_sha = read_prepared(args.prepared)
    if sha256_of(fixed) != fixed_sha:
        raise Refused(f"{fixed} is not the fixed set's qs view {args.prepared} records")
    done = args.side + ".done"
    side_sha = sha256_of(args.side)
    if not os.path.exists(done) or open(done, encoding="ascii").read().strip() != side_sha:
        raise Refused(f"{args.side} is not the file its stage wrote ({done})")

    pool_results = read_games_tsv(args.games)
    pool_leave = read_h(args.pool_games, pool_results)
    side_results = read_games_tsv(args.side_games_tsv)
    side_leave = read_h(args.side_games, side_results)
    if (len(pool_leave), len(pool_results)) != WANT["pool"]:
        raise Refused(f"H scores {len(pool_leave)} of {len(pool_results)} pool games differently, "
                      f"not phase 5's {WANT['pool'][0]} of {WANT['pool'][1]}")
    if (len(side_leave), len(side_results)) != WANT["side"][:2]:
        raise Refused(f"H scores {len(side_leave)} of {len(side_results)} side games differently, "
                      f"not phase 5's {WANT['side'][0]} of {WANT['side'][1]}")

    os.makedirs(args.out, exist_ok=True)
    shutil.copyfile(args.pool_games, outs["pool.games"])
    shutil.copyfile(args.side_games, outs["side.games"])
    pool_games_sha = sha256_of(args.pool_games)
    side_games_sha = sha256_of(args.side_games)
    if sha256_of(outs["pool.games"]) != pool_games_sha or sha256_of(outs["side.games"]) != side_games_sha:
        raise Refused("a copied games file is not its source's bytes")

    sets = {}
    sets["corpus"] = (base, filter_rows(base, outs["corpus.tsv"], pool_leave))
    sets["fixed"] = (fixed, filter_rows(fixed, outs["fixed_qs.tsv"], pool_leave))
    sets["side"] = (args.side, filter_rows(args.side, outs["side_qs_inside.tsv"], side_leave))

    rows_in, _, games_in, _, removed = sets["corpus"][1]
    if (rows_in, games_in) != (base_rows, base_games):
        raise Refused(f"{base} holds {rows_in} rows of {games_in} games, {args.base} records "
                      f"{base_rows} of {base_games}")
    got = {
        "corpus": (len(sets["corpus"][1][4]), games_in, sum(removed.values()), rows_in),
        "fixed": (len(sets["fixed"][1][4]), sets["fixed"][1][2], sum(sets["fixed"][1][4].values()),
                  sets["fixed"][1][0]),
        "side": (len(side_leave), len(side_results), sum(sets["side"][1][4].values())),
    }
    for name in ("corpus", "fixed", "side"):
        if got[name] != WANT[name]:
            raise Refused(f"{name}: H's games and rows read {got[name]}, phase 5 recorded {WANT[name]}")

    with open(outs["ids.tsv"], "w", encoding="utf-8") as handle:
        for name, leave, counts in (("corpus", pool_leave, sets["corpus"][1][4]),
                                    ("fixed", pool_leave, sets["fixed"][1][4]),
                                    ("side", side_leave, sets["side"][1][4])):
            for game in sorted(counts):
                recorded, h, ply, kind = leave[game]
                handle.write(f"{name}\t{game}\t{recorded:.1f}\t{h:.1f}\t{ply}\t{kind}\t{counts[game]}\n")
        for game in sorted(set(pool_leave) - set(sets["corpus"][1][4]) - set(sets["fixed"][1][4])):
            recorded, h, ply, kind = pool_leave[game]
            handle.write(f"pool\t{game}\t{recorded:.1f}\t{h:.1f}\t{ply}\t{kind}\t0\n")

    def turned(leave):
        t = {}
        for recorded, h, _ply, _kind in leave.values():
            key = f"{recorded:.1f}->{h:.1f}"
            t[key] = t.get(key, 0) + 1
        return ", ".join(f"{k} {v}" for k, v in sorted(t.items()))

    lines = [
        "S126 L2 filter, DEC-381 (4), phase 5's option L2 in DEC-373's form, adocs/data/S126_l2_filter.py",
        "rule      a game leaves when rule H's result (S126_phase5.py, policy hold) differs from its "
        "recorded result; every row of it leaves; no row of a kept game is touched",
        f"base      {os.path.abspath(args.base)}",
        f"prepared  {os.path.abspath(args.prepared)}",
        f"games     {os.path.abspath(args.games)}, {len(pool_results)} games, sha256 {sha256_of(args.games)}",
        f"h pool    {os.path.abspath(args.pool_games)}, sha256 {pool_games_sha}, copied to {outs['pool.games']}: "
        f"{len(pool_leave)} of {len(pool_results)} games scored differently ({turned(pool_leave)})",
        f"side games {os.path.abspath(args.side_games_tsv)}, {len(side_results)} games, sha256 "
        f"{sha256_of(args.side_games_tsv)}",
        f"h side    {os.path.abspath(args.side_games)}, sha256 {side_games_sha}, copied to {outs['side.games']}: "
        f"{len(side_leave)} of {len(side_results)} games scored differently ({turned(side_leave)})",
    ]
    label = {"corpus": "after", "fixed": "holdout", "side": "side"}
    for name in ("corpus", "fixed", "side"):
        source, (r_in, r_out, g_in, g_out, rem) = sets[name]
        out = outs[{"corpus": "corpus.tsv", "fixed": "fixed_qs.tsv", "side": "side_qs_inside.tsv"}[name]]
        lines.append(f"{name + '_in':9s} {source}: {r_in} rows, {g_in} games, sha256 {sha256_of(source)}, not touched")
        lines.append(f"{label[name]:9s} {os.path.abspath(out)}: {r_out} rows, {g_out} games, sha256 {sha256_of(out)}")
        lines.append(f"  removed {r_in - r_out} rows ({100.0 * (r_in - r_out) / r_in:.2f} %) of {len(rem)} games")
    lines.append(f"ids       {os.path.abspath(outs['ids.tsv'])}, sha256 {sha256_of(outs['ids.tsv'])}")
    lines.append("counts    every one phase 5 recorded, reproduced")
    with open(outs["filter.txt"], "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except Refused as error:
        print(f"refused: {error}")
        sys.exit(1)
