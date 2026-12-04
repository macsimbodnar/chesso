#!/usr/bin/env python3
"""S126's labels on a sample read after the filter (DEC-381 (4), DEC-387 (5)): one set's
rows less every game rule H scores differently, written as a new file. The rule and its
reading of H are adocs/data/S126_l2_filter.py's, imported and not repeated: H's result
from an adocs/data/S126_phase5.py `games` file of the same games (column `h_hold`, policy
`hold`) against the games file's recorded result; a game leaves whole when they differ.
Standard library only.

    python3 adocs/data/S126_l2_sample.py --data ROWS.tsv --games GAMES.tsv
        --h-games H.games --out OUT.tsv

ROWS is a datagen row file (seven columns, the game id the fifth), GAMES its games file
(`game result first_ply recurred_ply end_ply`), H.games the S126_phase5.py pass over the
same games (for HEAD's guard games, `--view qs --order s352` over the sample's pool).
Writes OUT by way of a .tmp renamed last and prints one record line, `l2-sample: ...`:
both files' rows, games and sha256, and H's count. Refuses an OUT that exists. Exit 0, or
exit 1 after a `refused:` line.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from S126_l2_filter import Refused, filter_rows, read_games_tsv, read_h, sha256_of  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("data", "games", "h-games", "out"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()
    for path in (args.out, args.out + ".tmp"):
        if os.path.exists(path):
            raise Refused(f"{path} exists: a filtered set is never written over")
    results = read_games_tsv(args.games)
    leave = read_h(args.h_games, results)
    r_in, r_out, g_in, g_out, removed = filter_rows(args.data, args.out, leave)
    turned = {}
    for recorded, h, _ply, _kind in leave.values():
        key = f"{recorded:.1f}->{h:.1f}"
        turned[key] = turned.get(key, 0) + 1
    print(f"l2-sample: H scores {len(leave)} of {len(results)} games differently "
          f"({', '.join(f'{k} {v}' for k, v in sorted(turned.items()))}; {os.path.abspath(args.h_games)}, "
          f"sha256 {sha256_of(args.h_games)}); {os.path.abspath(args.data)} {r_in} rows of {g_in} games, "
          f"sha256 {sha256_of(args.data)} -> {os.path.abspath(args.out)} {r_out} rows of {g_out} games, "
          f"sha256 {sha256_of(args.out)}; removed {r_in - r_out} rows of {len(removed)} games")


if __name__ == "__main__":
    try:
        main()
    except Refused as error:
        print(f"refused: {error}")
        sys.exit(1)
