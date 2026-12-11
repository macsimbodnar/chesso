#!/usr/bin/env python3
"""S423: the mutants of tools/mutants/ anchored on the engine's source text.

    python3 -I -B adocs/data/S423_mutants.py [--rev REV] [--lines]

Reads tools/mutants/*.py and the files they name at REV (default HEAD) through
`git show`, never the working tree, and prints the commit it read. Each mutant
file is data: `m(id, file, klass, note, (old, new), ...)` calls, run here with
an `m` that records them, as tools/mutation_check.py's load_mutants does. An
anchor is the exact text `old`, which the tool requires once in its file.

Per src/ file it prints the mutants, their (old, new) pairs, the distinct
lines the anchors cover, the pairs that span more than one line, the pairs
whose anchor holds comment text (any character of `old` inside a `//` or
`/* */` comment, read by S423_lines.py's scanner), and the mutant files that
name it. Then every mutant whose anchor holds comment text, by id and line,
and every anchor not found exactly once. With --lines, each file's anchored
lines as ranges with the mutant ids on them, which a refactor step reads to
know which mutants an edit of those lines re-anchors.
"""
import os
import subprocess
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from S423_lines import scan  # noqa: E402


def git(*args):
    return subprocess.run(["git"] + list(args), check=True, stdout=subprocess.PIPE).stdout


def load(rev):
    names = git("ls-tree", "--name-only", rev, "--", "tools/mutants/").decode().split()
    mutants = []
    for path in sorted(n for n in names if n.endswith(".py")):
        collected = []

        def m(mid, file, klass, note, *pairs, expected="killed", origin=None, _c=collected):
            _c.append(dict(id=mid, file=file, pairs=list(pairs), expected=expected))

        namespace = {"m": m, "M": []}
        source = git("show", "%s:%s" % (rev, path)).decode()
        exec(compile(source, path, "exec"), namespace)  # noqa: S102
        for entry in collected or namespace.get("M", []):
            entry["source"] = os.path.basename(path)
            mutants.append(entry)
    return mutants


def ranges(numbers):
    out, run = [], None
    for k in sorted(numbers):
        if run and k == run[1] + 1:
            run[1] = k
        else:
            run = [k, k]
            out.append(run)
    return ["%d" % a if a == b else "%d-%d" % (a, b) for a, b in out]


def main(argv):
    rev, show_lines = "HEAD", False
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--rev":
            rev = args.pop(0)
        elif a == "--lines":
            show_lines = True
        else:
            raise SystemExit(__doc__)
    sha = git("rev-parse", rev).decode().strip()
    print("mutants at: %s %s" % (rev, sha))
    mutants = load(rev)
    texts, masks = {}, {}
    stats = defaultdict(lambda: dict(mutants=set(), pairs=0, multi=0, comment=0, lines=set(),
                                     sources=set()))
    with_comment, broken = [], []
    on_line = defaultdict(lambda: defaultdict(set))
    for mu in mutants:
        f = mu["file"]
        if f not in texts:
            texts[f] = git("show", "%s:%s" % (rev, f)).decode("utf-8", "replace")
            masks[f] = scan(texts[f])[2]
        text, mask = texts[f], masks[f]
        st = stats[f]
        st["mutants"].add(mu["id"])
        st["sources"].add(mu["source"])
        for old, _new in mu["pairs"]:
            st["pairs"] += 1
            if "\n" in old.strip("\n"):
                st["multi"] += 1
            found = text.count(old)
            if found != 1:
                broken.append((mu["id"], f, found))
                continue
            at = text.find(old)
            first = text.count("\n", 0, at) + 1
            last = first + old.count("\n")
            for k in range(first, last + 1):
                st["lines"].add(k)
                on_line[f][k].add(mu["id"])
            if any(mask[at:at + len(old)]):
                st["comment"] += 1
                with_comment.append((mu["id"], f, first, mu["source"]))
    total_m = len({(mu["id"], mu["source"]) for mu in mutants})
    print("mutant files %d, mutants %d, pairs %d, declared equivalent: %s" % (
        len({mu["source"] for mu in mutants}), total_m,
        sum(len(mu["pairs"]) for mu in mutants),
        " ".join(sorted(mu["id"] for mu in mutants if mu["expected"] != "killed")) or "none"))
    print("%-28s %7s %5s %10s %13s %14s  mutant files" % (
        "file", "mutants", "pairs", "multi-line", "comment-text", "lines covered"))
    for f in sorted(stats, key=lambda k: (-len(stats[k]["mutants"]), k)):
        st = stats[f]
        print("%-28s %7d %5d %10d %13d %14d  %s" % (
            f, len(st["mutants"]), st["pairs"], st["multi"], st["comment"], len(st["lines"]),
            " ".join(sorted(st["sources"]))))
    print("mutants whose anchor holds comment text: %d (%d pairs)" % (
        len({(i, f) for i, f, _, _ in with_comment}), len(with_comment)))
    for mid, f, line, source in sorted(with_comment, key=lambda r: (r[1], r[2])):
        print("  %s %s:%d (%s)" % (mid, f, line, source))
    print("anchors not found exactly once: %d" % len(broken))
    for mid, f, found in broken:
        print("  %s %s found %d times" % (mid, f, found))
    if show_lines:
        for f in sorted(on_line):
            print("anchored lines of %s:" % f)
            groups = defaultdict(list)
            for k, ids in on_line[f].items():
                groups[tuple(sorted(ids))].append(k)
            for ids, lines in sorted(groups.items(), key=lambda g: min(g[1])):
                print("  %s %s" % (",".join(ranges(lines)), " ".join(ids)))


if __name__ == "__main__":
    main(sys.argv[1:])
