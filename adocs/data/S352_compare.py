#!/usr/bin/env python3
"""S352 accept (5): two datagen runs with the same arguments and seed, one by
the datagen before S352 and one by S352's, differ only in the games that
ended on a mate with the halfmove clock at 100, and there only in the label.
Stdlib only.

    python3 adocs/data/S352_compare.py BEFORE_DIR AFTER_DIR [BOUND_IDS]

Each directory holds one run: generate.log (datagen's own stderr),
games.tsv (--games-out) and pool.tsv.root and pool.tsv.qs (--leaf root,qs).
It holds, or exits 1 naming the first thing that does not:

  - the two games files name the same games, and each game's line is the
    same but for the result; every game whose result differs is 0.5 before
    and 1 or 0 after. Those are the CHANGED games.
  - every leaf file holds, game by game, the same rows in the same order; a
    row of an unchanged game is the same bytes, and a row of a changed game
    is the same but for its result, which is its game's.
  - the two logs' settings, filter, leaf, coverage and walk lines are the
    same, and their `repetition:` lines differ only by the changed games
    that recurred: S331's line counts a recurred game ended 1 or 0 apart.

So the games are the same games -- the seed's mapping to games, the moves, the
searches, the rows and their order within a game -- and the fix moved the
labels of the changed games and nothing else. Rows of different games may
interleave in another order: datagen writes a game when its worker finishes
it, so the file order is the threads' and not the seed's.

BOUND_IDS, adocs/data/S352_count.py's --ids file over the before run, is
the games the records of that run could not clear. Every changed game must
be among them, and a changed game the count found a mating line for must
have the result that line's mate gives; the rest of the bound is its slack.
That is what says a changed game is a mate with the clock at 100: datagen
writes no final position, so nothing in the two runs' files says it alone.
"""
import re
import sys

LEAVES = ("root", "qs")
LOG_PREFIXES = ("datagen:", "filter:", "leaf ", "coverage ", "  ", "walk:")
REPETITION = re.compile(
    r"^repetition: (\d+) games reached a position that had occurred before, "
    r"which drew a game until S331; (\d+) of them ended other than drawn, "
    r"(\d+) won by White and (\d+) lost; (\d+) positions passed in them, a "
    r"root row each, (\d+) before the first recurrence; (\d+) openings ended "
    r"on one, discarded until S331$")


def fail(message):
    print("S352-COMPARE: FAILS, " + message)
    sys.exit(1)


def read_games(path):
    games = {}
    with open(path, encoding="ascii") as handle:
        for text in handle:
            fields = text.rstrip("\n").split("\t")
            if len(fields) != 5:
                fail("%s: a line of %d fields" % (path, len(fields)))
            games[int(fields[0])] = fields
    return games


def read_rows(path):
    """Per game, its rows in file order, each split into its fields."""
    rows = {}
    with open(path, encoding="ascii") as handle:
        for text in handle:
            fields = text.rstrip("\n").split("\t")
            if len(fields) != 7:
                fail("%s: a row of %d fields" % (path, len(fields)))
            rows.setdefault(int(fields[4]), []).append(fields)
    return rows


def read_log(path):
    with open(path, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle]


def one_match(pattern, lines, path, required):
    found = [pattern.match(line) for line in lines]
    found = [match for match in found if match]
    if len(found) > 1:
        fail("%s: %d lines of one kind" % (path, len(found)))
    if not found:
        if required:
            fail("%s: no line of the kind %s" % (path, pattern.pattern[:20]))
        return None
    return [int(value) for value in found[0].groups()]


def main():
    if len(sys.argv) not in (3, 4):
        print(__doc__.split("\n\n")[1])
        sys.exit(2)

    before_dir, after_dir = sys.argv[1], sys.argv[2]

    before_games = read_games(before_dir + "/games.tsv")
    after_games = read_games(after_dir + "/games.tsv")

    if set(before_games) != set(after_games):
        fail("the games files name different games")

    changed = {}
    for game, before in before_games.items():
        after = after_games[game]
        if before == after:
            continue
        if before[:1] + before[2:] != after[:1] + after[2:]:
            fail("game %d: its games lines differ past the result: %s | %s" %
                 (game, before, after))
        if before[1] != "0.5" or after[1] not in ("1.0", "0.0"):
            fail("game %d: result %s before, %s after" %
                 (game, before[1], after[1]))
        changed[game] = after[1]

    print("games: %d in each run, %d changed (%d to 1.0, %d to 0.0)" %
          (len(before_games), len(changed),
           sum(1 for r in changed.values() if r == "1.0"),
           sum(1 for r in changed.values() if r == "0.0")))

    for leaf in LEAVES:
        before_rows = read_rows("%s/pool.tsv.%s" % (before_dir, leaf))
        after_rows = read_rows("%s/pool.tsv.%s" % (after_dir, leaf))

        if set(before_rows) != set(after_rows):
            fail("leaf %s: the files hold rows of different games" % leaf)

        total = 0
        relabelled = 0
        for game, before in before_rows.items():
            after = after_rows[game]
            if len(before) != len(after):
                fail("leaf %s, game %d: %d rows before, %d after" %
                     (leaf, game, len(before), len(after)))
            total += len(before)
            for old, new in zip(before, after):
                if game not in changed:
                    if old != new:
                        fail("leaf %s, game %d, unchanged: a row differs: "
                             "%s | %s" % (leaf, game, old, new))
                    continue
                if old[:1] + old[2:] != new[:1] + new[2:]:
                    fail("leaf %s, game %d: a row differs past the result: "
                         "%s | %s" % (leaf, game, old, new))
                if old[1] != "0.5" or new[1] != changed[game]:
                    fail("leaf %s, game %d: a row's result %s before, %s "
                         "after, the game's %s" %
                         (leaf, game, old[1], new[1], changed[game]))
                relabelled += 1

        print("leaf %s: %d rows in each run, the same but %d labels, all in "
              "the changed games" % (leaf, total, relabelled))

    before_log = read_log(before_dir + "/generate.log")
    after_log = read_log(after_dir + "/generate.log")

    kept_before = [line for line in before_log
                   if line.startswith(LOG_PREFIXES)]
    kept_after = [line for line in after_log if line.startswith(LOG_PREFIXES)]
    if kept_before != kept_after:
        for old, new in zip(kept_before, kept_after):
            if old != new:
                fail("the logs differ: %s | %s" % (old, new))
        fail("the logs hold %d and %d such lines" %
             (len(kept_before), len(kept_after)))
    print("log: %d settings, filter, leaf, coverage and walk lines, the same" %
          len(kept_before))

    rep_before = one_match(REPETITION, before_log,
                           before_dir + "/generate.log", True)
    rep_after = one_match(REPETITION, after_log, after_dir + "/generate.log",
                          True)
    recurred = {game for game, fields in before_games.items()
                if int(fields[3]) >= 0 and fields[3] != fields[2]}
    won = sum(1 for g in changed if g in recurred and changed[g] == "1.0")
    lost = sum(1 for g in changed if g in recurred and changed[g] == "0.0")
    moved = list(rep_before)
    moved[1] += won + lost
    moved[2] += won
    moved[3] += lost
    if rep_after != moved:
        fail("repetition: before %s, after %s, expected after %s" %
             (rep_before, rep_after, moved))
    print("repetition: before %s, after %s; %d changed games recurred, "
          "the difference" % (rep_before, rep_after, won + lost))

    if len(sys.argv) == 4:
        bound = {}
        with open(sys.argv[3], encoding="ascii") as handle:
            for text in handle:
                game, why = text.rstrip("\n").split("\t")
                bound[int(game)] = why
        missing = sorted(set(changed) - set(bound))
        if missing:
            fail("changed games S352_count.py cleared: %s" % missing[:20])
        for game in changed:
            if bound[game].startswith("possible ") and \
                    bound[game].split()[1] != changed[game]:
                fail("game %d: changed to %s, its mating line gives %s" %
                     (game, changed[game], bound[game].split()[1]))
        why = {}
        for game in changed:
            kind = ("possible" if bound[game].startswith("possible ")
                    else bound[game])
            why[kind] = why.get(kind, 0) + 1
        print("bound: every changed game is in it (%s); %d of its %d games "
              "did not change" %
              (", ".join("%s %d" % item for item in sorted(why.items()))
               or "none changed", len(bound) - len(changed), len(bound)))

    print("S352-COMPARE: HOLDS")


if __name__ == "__main__":
    main()
