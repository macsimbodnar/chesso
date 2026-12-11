#!/usr/bin/env python3
"""S423: what a moved line can change in src/'s objects -- `assert`, `__LINE__`
and their kin per file, and whether the release build defines NDEBUG.

    python3 -I -B adocs/data/S423_asserts.py [--rev REV] [--build DIR]

Reads each file git tracks under src/ at REV (default HEAD) through `git show`
and prints the commit. Per file: the `assert(` calls in code (comments and
literals blanked by S423_lines.py's scanner; `static_assert` not counted), the
names that embed a line, a path or a function name (`__LINE__`, `__FILE__`,
`__func__`, `__PRETTY_FUNCTION__`, `__builtin_LINE`, `source_location`) and any
`#undef NDEBUG`. With --build DIR (a configured build), it also reads
DIR/compile_commands.json: the src/ entries and how many lack -DNDEBUG, and,
for every object under DIR/src, the strings that name a source file
(`strings -a`) -- in a release object, the FILE symbol's basename only.

Why: tools/object_identity.py compares the Release and the tune objects. An
`assert` embeds `__LINE__` and `__FILE__` only when NDEBUG is not defined, so a
comment edit that moves lines changes the Debug objects of every unit asserting
below it and, while NDEBUG is defined, nothing in these two builds.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from S423_lines import scan  # noqa: E402

LINE_NAMES = re.compile(r"__LINE__|__FILE__|__func__|__PRETTY_FUNCTION__|__builtin_LINE|source_location")


def git(*args):
    return subprocess.run(["git"] + list(args), check=True, stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")


def main(argv):
    rev, build = "HEAD", None
    while argv:
        if argv[0] == "--rev" and len(argv) > 1:
            rev, argv = argv[1], argv[2:]
        elif argv[0] == "--build" and len(argv) > 1:
            build, argv = argv[1], argv[2:]
        else:
            raise SystemExit(__doc__)
    sha = git("rev-parse", rev).strip()
    print("src/ at: %s %s" % (rev, sha))
    print("%-28s %7s %10s %13s" % ("file", "assert(", "line names", "undef NDEBUG"))
    totals = [0, 0, 0]
    asserting = 0
    for path in git("ls-tree", "-r", "--name-only", sha, "src/").split():
        text = git("show", "%s:%s" % (sha, path))
        _flags, code, _mask = scan(text)
        counts = [len(re.findall(r"\bassert\s*\(", code)),
                  len(LINE_NAMES.findall(code)),
                  len(re.findall(r"#\s*undef\s+NDEBUG", code))]
        totals = [a + b for a, b in zip(totals, counts)]
        asserting += 1 if counts[0] else 0
        print("%-28s %7d %10d %13d" % (path, counts[0], counts[1], counts[2]))
    print("%-28s %7d %10d %13d   (%d files assert)" % ("TOTAL", totals[0], totals[1], totals[2], asserting))
    if build:
        with open(os.path.join(build, "compile_commands.json")) as f:
            entries = [e for e in json.load(f) if "/src/" in e["file"]]
        print()
        print("%s: %d src/ compile entries, %d without -DNDEBUG" % (
            build, len(entries), sum("-DNDEBUG" not in e["command"] for e in entries)))
        objects = []
        for root, _dirs, names in os.walk(os.path.join(build, "src")):
            objects += [os.path.join(root, n) for n in names if n.endswith(".o")]
        print("objects under %s/src: %d; strings naming a source file, per object:" % (build, len(objects)))
        for obj in sorted(objects):
            out = subprocess.run(["strings", "-a", obj], check=True, stdout=subprocess.PIPE).stdout.decode(
                "utf-8", "replace").split("\n")
            named = sorted(set(s for s in out if re.search(r"/src/|\.(cpp|hpp|S)\b", s)))
            print("  %-60s %s" % (os.path.relpath(obj, build), " ".join(named) if named else "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
