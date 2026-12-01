#!/usr/bin/env python3
"""S126's training corpus, DEC-373 (2): S122's prepared corpus less the rows of
406 games, by game id, written as a new file. S122's own files are read and
never written. Standard library only.

    python3 adocs/data/S126_filter.py --prepared PREPARED.txt --games GAMES.tsv \\
        --bound adocs/data/S352_count.txt --out DIR

PREPARED is S122's prepared.txt (adocs/data/S122_corpus.sh record): it names
the corpus, its sha256 and row count, and the fixed set's qs view with its
sha256; each is checked against the file before anything is read further.
GAMES is S122's pool's games file, `game result first_ply recurred_ply
end_ply` (tools/datagen.cpp --games-out).

THE 406 GAMES, written before the filter ran:
  - the 9 S352_count.py could not clear, a mate with the halfmove clock at 100
    possibly labelled a draw (2026-12-01_adversarial-F06): the `--ids, the
    bound's games:` block of adocs/data/S352_count.txt, read as recorded, each
    checked here to be a game the games file scores 0.5 and not one at the cap;
  - the 397 stopped at datagen's 400-ply cap and scored 0.5, by S352_count.py's
    own rule: result 0.5 and end_ply - first_ply >= --max-plies, 400 (datagen's
    default, which the corpus's command line leaves).
The two sets are disjoint by that rule, which classes a capped game before
anything else. Refused unless the counts are 9 and 397, DEC-373's.

Writes DIR/corpus.tsv (by way of a .tmp renamed last), DIR/ids.tsv (one line a
game: id, reason, result, rows removed from the corpus, rows in the fixed
set's qs view) and DIR/filter.txt, the record: both sha256, the row and game
counts before and after, the rows removed by reason, and what the fixed set
holds of the 406, counted and not touched (DEC-373 (3)). Refuses a DIR that
holds any of the three. Exit 0 with the record printed, or exit 1 after a
`refused:` line; adocs/data/S126_refit.sh filter runs it and prints the marker.
"""
import argparse
import hashlib
import os
import sys

MAX_PLIES = 400
WANT_POSSIBLE = 9
WANT_CAPPED = 397
BLOCK = "--ids, the bound's games:"


class Refused(Exception):
    pass


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_prepared(path):
    record = {"views": {}}
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    if "S122-PREPARED" not in lines:
        raise Refused(f"{path} has no S122-PREPARED stamp")
    for line in lines:
        words = line.split()
        if not words:
            continue
        if words[0] in ("corpus", "sha256", "rows", "games") and len(words) == 2:
            record[words[0]] = words[1]
        elif words[0] == "view" and len(words) == 4:
            record["views"][words[1]] = (words[2], words[3])
    for key in ("corpus", "sha256", "rows"):
        if key not in record:
            raise Refused(f"{path} names no {key}")
    if "qs" not in record["views"]:
        raise Refused(f"{path} names no qs view")
    return record


def read_bound(path):
    """The game ids of S352_count.txt's `--ids` block, as recorded."""
    ids = []
    inside = False
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            text = line.rstrip("\n")
            if text == BLOCK:
                if inside or ids:
                    raise Refused(f"{path} holds the ids block twice")
                inside = True
                continue
            if not inside:
                continue
            if not text.strip():
                if ids:
                    inside = False
                continue
            fields = text.split("\t")
            if len(fields) != 2 or not fields[0].isdigit() or not fields[1].startswith("possible "):
                raise Refused(f"{path}: an ids line that is not `<game>\\tpossible <result>`: {text}")
            ids.append(int(fields[0]))
    if not ids:
        raise Refused(f"{path} holds no `{BLOCK}` block")
    return ids


def read_games(path):
    games = {}
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 5:
                raise Refused(f"{path} line {number}: {len(fields)} fields, not 5")
            game = int(fields[0])
            if game in games:
                raise Refused(f"{path}: game {game} twice")
            games[game] = (float(fields[1]), int(fields[2]), int(fields[4]))
    return games


def count_by_game(path, ids):
    """Rows and games of `ids` in a seven-column file, and its rows and games."""
    per_game = {}
    rows = 0
    seen = set()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            fields = line.split("\t", 6)
            if len(fields) != 7:
                raise Refused(f"{path}: a row without seven fields")
            game = int(fields[4])
            rows += 1
            seen.add(game)
            if game in ids:
                per_game[game] = per_game.get(game, 0) + 1
    return per_game, rows, len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--prepared", required=True)
    parser.add_argument("--games", required=True)
    parser.add_argument("--bound", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    out_corpus = os.path.join(args.out, "corpus.tsv")
    out_ids = os.path.join(args.out, "ids.tsv")
    out_record = os.path.join(args.out, "filter.txt")
    for path in (out_corpus, out_ids, out_record, out_corpus + ".tmp"):
        if os.path.exists(path):
            raise Refused(f"{path} exists: the filtered corpus is never written over")

    prepared = read_prepared(args.prepared)
    corpus = prepared["corpus"]
    qs_view, qs_sha = prepared["views"]["qs"]
    before_sha = sha256_of(corpus)
    if before_sha != prepared["sha256"]:
        raise Refused(f"{corpus} has sha256 {before_sha}, {args.prepared} records {prepared['sha256']}")
    if sha256_of(qs_view) != qs_sha:
        raise Refused(f"{qs_view} is not the fixed set's qs view {args.prepared} records")

    games = read_games(args.games)
    possible = read_bound(args.bound)
    capped = sorted(g for g, (result, first, end) in games.items()
                    if result == 0.5 and end - first >= MAX_PLIES)
    for game in possible:
        if game not in games:
            raise Refused(f"bound game {game} is not in {args.games}")
        result, first, end = games[game]
        if result != 0.5:
            raise Refused(f"bound game {game} is scored {result} in {args.games}, not 0.5")
        if end - first >= MAX_PLIES:
            raise Refused(f"bound game {game} is a capped game too")
    if len(set(possible)) != WANT_POSSIBLE or len(capped) != WANT_CAPPED:
        raise Refused(f"{len(set(possible))} possible and {len(capped)} capped games, "
                      f"not DEC-373's {WANT_POSSIBLE} and {WANT_CAPPED}")
    reason = {g: "possible" for g in possible}
    reason.update({g: "capped" for g in capped})
    ids = set(reason)
    if len(ids) != WANT_POSSIBLE + WANT_CAPPED:
        raise Refused(f"{len(ids)} games, not {WANT_POSSIBLE + WANT_CAPPED}")

    os.makedirs(args.out, exist_ok=True)
    removed = {}
    rows_in = rows_out = 0
    games_in = set()
    games_out = set()
    with open(corpus, encoding="utf-8") as source, \
            open(out_corpus + ".tmp", "w", encoding="utf-8") as sink:
        for line in source:
            fields = line.split("\t", 6)
            if len(fields) != 7:
                raise Refused(f"{corpus}: a row without seven fields")
            game = int(fields[4])
            rows_in += 1
            games_in.add(game)
            if game in ids:
                removed[game] = removed.get(game, 0) + 1
                continue
            sink.write(line)
            rows_out += 1
            games_out.add(game)
    if rows_in != int(prepared["rows"]):
        raise Refused(f"{corpus} holds {rows_in} rows, {args.prepared} records {prepared['rows']}")
    os.replace(out_corpus + ".tmp", out_corpus)
    after_sha = sha256_of(out_corpus)

    held, held_rows, held_games = count_by_game(qs_view, ids)

    with open(out_ids, "w", encoding="utf-8") as handle:
        for game in sorted(ids):
            handle.write(f"{game}\t{reason[game]}\t{games[game][0]:.1f}\t{removed.get(game, 0)}\t"
                         f"{held.get(game, 0)}\n")

    by = {"possible": [0, 0, 0, 0], "capped": [0, 0, 0, 0]}
    for game in ids:
        entry = by[reason[game]]
        entry[0] += removed.get(game, 0)
        entry[1] += 1 if game in removed else 0
        entry[2] += held.get(game, 0)
        entry[3] += 1 if game in held else 0

    lines = [
        "S126 filtered training corpus, DEC-373 (2), adocs/data/S126_filter.py",
        f"prepared  {os.path.abspath(args.prepared)}",
        f"games     {os.path.abspath(args.games)}, {len(games)} games",
        f"bound     {os.path.abspath(args.bound)}, its `{BLOCK}` block",
        f"rule      the {WANT_POSSIBLE} games of the bound, and every game scored 0.5 with "
        f"end_ply - first_ply >= {MAX_PLIES} (S352_count.py's), {len(ids)} games",
        f"before    {corpus}: {rows_in} rows, {len(games_in)} games, sha256 {before_sha}",
        f"after     {os.path.abspath(out_corpus)}: {rows_out} rows, {len(games_out)} games, "
        f"sha256 {after_sha}",
        f"removed   {rows_in - rows_out} rows of {len(removed)} games",
    ]
    for name in ("possible", "capped"):
        rows, present, vrows, vgames = by[name]
        total = WANT_POSSIBLE if name == "possible" else WANT_CAPPED
        lines.append(f"  {name:8s}  {total} games: {rows} rows of {present} games in the corpus; "
                     f"the fixed set's qs view holds {vrows} rows of {vgames}")
    lines.append(f"fixed set {qs_view}: {held_rows} rows, {held_games} games, sha256 {qs_sha}, "
                 f"not touched; it holds {sum(held.values())} rows of {len(held)} of the "
                 f"{len(ids)} games")
    lines.append(f"neither   {len(ids) - len(set(removed) | set(held))} of the {len(ids)} have a row in "
                 "the corpus or the fixed set's qs view (the split's 46 rows a game and the "
                 "recipe's band)")
    lines.append(f"ids       {os.path.abspath(out_ids)}, sha256 {sha256_of(out_ids)}")
    lines.append(f"possible  {' '.join(str(g) for g in sorted(possible))}")
    with open(out_record, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except Refused as error:
        print(f"refused: {error}")
        sys.exit(1)
