#!/usr/bin/env python3
"""S423: what the pending step files cite in, and say they touch of, src/.

    python3 -I -B adocs/data/S423_citations.py [--rev REV]

Reads the step files under adocs/plan_todo/ and adocs/plan_current/ and the
src/ files they cite at REV (default HEAD) through `git show`, never the
working tree, and prints the commit it read. A citation is recognised by
tools/plan_prose_check.py's own reader (`paragraphs`, `unfenced`, `refs_in`,
imported, not copied), the form `--citations` gates: a backticked path and
then a backticked symbol or a quoted phrase. Here only those into src/ are
kept. A symbol resolves when it occurs as a whole word in the file's code with
comments and the contents of literals blanked (S423_lines.py's scanner); a
refactor step that renames, moves or deletes it turns `--citations` red until
the citing step file follows.

Then each pending step whose `touches:` names a path under src/, with those
paths, which `--touches` reads: a step that names a src/ file a refactor
step edits has to land before it, or be rebased on it.
"""
import importlib.util
import os
import re
import subprocess
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from S423_lines import scan  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location(
    "plan_prose_check", os.path.join(ROOT, "tools", "plan_prose_check.py"))
ppc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ppc)

SRC_PATH = re.compile(r"\bsrc/[A-Za-z0-9_./-]+")


def git(*args):
    return subprocess.run(["git", "-C", ROOT] + list(args), check=True,
                          stdout=subprocess.PIPE).stdout


def main(argv):
    rev = "HEAD"
    if argv[:1] == ["--rev"]:
        rev = argv[1]
    elif argv:
        raise SystemExit(__doc__)
    sha = git("rev-parse", rev).decode().strip()
    print("pending step files and src/ at: %s %s" % (rev, sha))
    tracked = set(git("ls-tree", "-r", "--name-only", rev).decode().split("\n")) - {""}
    byname = defaultdict(list)
    for p in tracked:
        byname[os.path.basename(p)].append(p)
    byname = {b: v[0] for b, v in byname.items() if len(v) == 1}
    steps = sorted(p for p in tracked if re.match(r"adocs/plan_(todo|current)/S\d{3}_.*\.md$", p))
    code_cache = {}
    per_file = defaultdict(list)
    touching = []
    for step in steps:
        text = git("show", "%s:%s" % (rev, step)).decode("utf-8", "replace")
        sid = os.path.basename(step)[:4]
        for first, para in ppc.paragraphs(ppc.unfenced(text)):
            for _line, spelled, resolved, kind, what in ppc.refs_in(para, first, tracked, byname):
                target = resolved or spelled
                if not target or not target.startswith("src/") or kind not in ("symbol", "phrase"):
                    continue
                if target not in code_cache:
                    src = git("show", "%s:%s" % (rev, target)).decode("utf-8", "replace") \
                        if target in tracked else None
                    code_cache[target] = (src, scan(src)[1] if src is not None else None)
                src, code = code_cache[target]
                if kind == "symbol":
                    ok = code is not None and re.search(r"\b" + re.escape(what) + r"\b", code)
                else:
                    flat = " ".join(what.split()).lower()
                    ok = src is not None and flat in " ".join(src.split()).lower()
                per_file[target].append((sid, kind, " ".join(what.split()), bool(ok)))
        for raw in text.split("\n"):
            if raw.startswith("touches:"):
                paths = sorted(set(SRC_PATH.findall(raw)) | ({"src/"} if re.search(r"(?<!no )\bsrc/(?![\w.])", raw) else set()))
                if paths:
                    touching.append((sid, paths))
                break
    total = sum(len(v) for v in per_file.values())
    print("citations into src/ from %d pending step files: %d (%d symbol, %d phrase), %d not resolving" % (
        len(steps), total,
        sum(1 for v in per_file.values() for c in v if c[1] == "symbol"),
        sum(1 for v in per_file.values() for c in v if c[1] == "phrase"),
        sum(1 for v in per_file.values() for c in v if not c[3])))
    for f in sorted(per_file, key=lambda k: (-len(per_file[k]), k)):
        print("%-28s %3d  %s" % (f, len(per_file[f]), "; ".join(
            "%s %s%s" % (sid, what, "" if ok else " (NOT FOUND)") for sid, _k, what, ok in per_file[f])))
    print("pending steps whose touches: names src/: %d" % len(touching))
    by_path = defaultdict(list)
    for sid, paths in touching:
        print("  %s %s" % (sid, " ".join(paths)))
        for p in paths:
            by_path[p].append(sid)
    print("by path:")
    for p in sorted(by_path):
        print("  %-28s %s" % (p, " ".join(by_path[p])))


if __name__ == "__main__":
    main(sys.argv[1:])
