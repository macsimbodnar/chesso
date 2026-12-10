#!/usr/bin/env python3
"""S357: how many games of a recorded datagen run stopped at --max-plies,
the games whose last position terminal_result() never read before S357. Stdlib
only:

    python3 -I -B adocs/data/S357_count.py LOG [LOG ...]

Each LOG is a run's own log carrying its `command   datagen ...` line, as
S331's, S122's and S126's scripts write it. The run's --games-out file is read
from that command, relative to the log's directory; --max-plies from the same
command, or 400, `options_t`'s default in tools/datagen.cpp, when the command
does not name it.

A game played every move the cap allows when its end ply is its first ply plus
--max-plies (the games file's fifth and third columns, S331): the loop stops on
the cap only after its last move, and every other stop -- the rules,
adjudication, a search with no move, a refused move -- comes before a move.
Those games are the upper bound on the games the cap scored 0.5 where the
position reached was a mate. Whether that position was over is not recorded:
no row is marked as the position a game stopped on, no run writes the move
that reached it or a move list, and a stop position with no legal move is
never a row -- the cap asks no search there, so no root row, and the walks
refuse it (rules_decide() in src/leaf_walk.cpp), so no qs or pv row. This
script does not narrow the bound; S352_count.py's replay from a game's last
root row is the form that could.

Prints the capped games by their result: a run before S357 scores every one
0.5. Refuses a run whose games file does not hold --games lines or which holds
a game longer than the cap.
"""
import os
import shlex
import sys

DEFAULT_MAX_PLIES = 400


def read_command(log):
    with open(log, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("command ") and " datagen " in " " + line[8:]:
                return shlex.split(line[len("command"):].strip())
    raise SystemExit("%s: no `command   datagen ...` line" % log)


def option(words, name, default=None):
    if name in words:
        return words[words.index(name) + 1]
    return default


def count(log):
    words = read_command(log)
    games_out = option(words, "--games-out")
    if games_out is None:
        raise SystemExit("%s: the command names no --games-out" % log)

    path = os.path.join(os.path.dirname(os.path.abspath(log)), games_out)
    max_plies = int(option(words, "--max-plies", DEFAULT_MAX_PLIES))
    booked = int(option(words, "--games"))

    games = 0
    capped = 0
    capped_results = {}
    longer = 0

    with open(path, encoding="utf-8") as handle:
        for line in handle:
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 5:
                raise SystemExit("%s: not five columns: %r" % (path, line))
            result = fields[1]
            length = int(fields[4]) - int(fields[2])
            games += 1
            if length == max_plies:
                capped += 1
                capped_results[result] = capped_results.get(result, 0) + 1
            elif length > max_plies:
                longer += 1

    if games != booked:
        raise SystemExit("%s: %d games, the command booked %d" % (path, games, booked))
    if longer != 0:
        raise SystemExit("%s: %d games longer than --max-plies" % (path, longer))

    print("%s" % log)
    print("  command   %s" % " ".join(words))
    print("  games     %s, --max-plies %d%s" % (
        path, max_plies,
        "" if "--max-plies" in words else " (not named: the default)"))
    print("  stopped at the cap: %d of %d games (%.2f %%), by result %s" % (
        capped, games, 100.0 * capped / games,
        ", ".join("%s %d" % (result, capped_results[result])
                  for result in sorted(capped_results)) or "none"))
    return capped, games


def main(argv):
    if not argv:
        raise SystemExit(__doc__)

    total_capped = 0
    total_games = 0

    for log in argv:
        capped, games = count(log)
        total_capped += capped
        total_games += games

    print("all: %d of %d games stopped at the cap" % (total_capped, total_games))
    print("each count is an upper bound on the games scored 0.5 on a mate, not "
          "a count of them: no row is marked as the position a game stopped on, "
          "and a stop position with no legal move is never a row")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
