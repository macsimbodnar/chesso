#!/usr/bin/env python3
"""S423: every struct of the engine's sources, its size, alignment and field
offsets as the compiler lays them out, in the release and the tune build.

    python3 -I -B adocs/data/S423_structs.py BUILD SCRATCH

BUILD is a configured Release build directory of this checkout (its
compile_commands.json is read); SCRATCH a directory for the objects, created
if absent. Each src/*.cpp unit of the engine library is compiled once with
BUILD's own command line plus `-g -fno-eliminate-unused-debug-types -w`, so
every type it sees is in its debug information, and once more with
`-DCHESSO_TUNE` added, which is what the tune build adds; evaluation.cpp a
third time with `-DCHESSO_TRACE`, the trace library's define. Then
`gdb -batch -ex 'ptype /o <type>'` on each object reads each struct the
sources define (`struct name_t` at the start of a line, in src/; `eval_trace::`
for the two in that namespace). The layout of a type is the same in every
object that holds it, which the script checks and refuses otherwise; a type
whose layout differs between the release and the tune build is printed twice.
`-O` does not change a layout under the Itanium C++ ABI g++ follows, and the
flags kept are the build's.

Compiles the working tree's src/: it prints HEAD's sha and refuses when
`git status --porcelain -- src/` is not empty. Run at nice 19.
"""
import json
import os
import re
import shlex
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TYPE_DEF = re.compile(r"^\s*(?:typedef\s+)?struct\s+([a-z][a-z0-9_]*_t)\b(?!\s*;)", re.M)


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


def engine_commands(build):
    with open(os.path.join(build, "compile_commands.json")) as handle:
        entries = json.load(handle)
    out = {}
    for e in entries:
        if "/chesso_engine.dir/" in e["command"] and e["file"].endswith(".cpp"):
            out[os.path.basename(e["file"])] = (e["directory"], shlex.split(e["command"]))
    return out


def compile_unit(directory, words, obj, extra):
    words = list(words)
    i = words.index("-o")
    words[i + 1] = obj
    words[1:1] = extra + ["-g", "-fno-eliminate-unused-debug-types", "-w"]
    run(words, cwd=directory)


def gdb(obj, command):
    return subprocess.run(["gdb", "-batch", "-nx", "-ex", "set max-value-size unlimited",
                           "-ex", "set width 0", "-ex", command, obj],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout


def ptype(obj, name):
    """The layout of `name` in obj, or None. A name gdb does not know as
    written is looked up by `info types` as an instantiation (`name<...>`) or
    inside an anonymous namespace, the two spellings src/ uses."""
    text = gdb(obj, "ptype /o " + name).strip()
    if "type = struct" in text:
        return text
    listed = gdb(obj, "info types " + name)
    wanted = re.compile(r"(\(anonymous namespace\)::)?%s(<[^>]*>)?" % re.escape(name))
    for spelled in re.findall(r"^\d+:\s+(.+);$", listed, re.M):
        if not wanted.fullmatch(spelled):
            continue
        quoted = "'%s'" % spelled if "(anonymous" in spelled else spelled
        text = gdb(obj, "ptype /o " + quoted).strip()
        if "type = struct" in text:
            return text
    return None


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    build, scratch = (os.path.abspath(a) for a in argv)
    head = run(["git", "-C", ROOT, "rev-parse", "HEAD"]).stdout.decode().strip()
    dirty = run(["git", "-C", ROOT, "status", "--porcelain", "--", "src/"]).stdout.decode()
    if dirty:
        raise SystemExit("src/ differs from HEAD:\n" + dirty)
    print("structs of src/ at HEAD %s (working tree clean under src/)" % head)
    os.makedirs(scratch, exist_ok=True)
    names = []
    for f in sorted(os.listdir(os.path.join(ROOT, "src"))):
        if f.endswith((".hpp", ".cpp")):
            with open(os.path.join(ROOT, "src", f)) as handle:
                text = handle.read()
            for name in TYPE_DEF.findall(text):
                qual = "eval_trace::" + name if f == "eval_trace.hpp" else name
                if qual not in names:
                    names.append(qual)
    commands = engine_commands(build)
    variants = [("release", []), ("tune", ["-DCHESSO_TUNE"])]
    objects = {}
    for variant, extra in variants:
        for unit, (directory, words) in sorted(commands.items()):
            obj = os.path.join(scratch, "%s_%s.o" % (variant, unit))
            compile_unit(directory, words, obj, extra)
            objects.setdefault(variant, []).append(obj)
    directory, words = commands["evaluation.cpp"]
    trace_obj = os.path.join(scratch, "trace_evaluation.cpp.o")
    compile_unit(directory, words, trace_obj, ["-DCHESSO_TRACE"])
    objects["trace"] = [trace_obj]
    print("compiled: %s" % ", ".join("%s %d units" % (v, len(o)) for v, o in objects.items()))
    print("command of each: the build's own for the unit, plus -g -fno-eliminate-unused-debug-types -w"
          " (and -DCHESSO_TUNE, or -DCHESSO_TRACE for the trace object)")
    print()
    summary = []
    for name in names:
        layouts = {}
        for variant in ("release", "tune", "trace"):
            seen = {}
            for obj in objects[variant]:
                text = ptype(obj, name)
                if text is not None:
                    seen.setdefault(text, []).append(os.path.basename(obj))
            if len(seen) > 1:
                raise SystemExit("%s: %d different layouts in the %s objects" % (name, len(seen), variant))
            if seen:
                layouts[variant] = next(iter(seen))
        if not layouts:
            summary.append((name, "not found (a type local to a function)", "", ""))
            continue
        shown = []
        for variant, text in layouts.items():
            if any(text == t for _, t in shown):
                continue
            shown.append((variant, text))
        for variant, text in shown:
            same = [v for v, t in layouts.items() if t == text]
            print("== %s (%s)" % (name, ", ".join(same)))
            print(text)
            print()
            size = (re.findall(r"/\* total size \(bytes\):\s*(\d+)\s*\*/", text) or [None])[-1]
            holes = sum(int(x) for x in re.findall(r"/\* XXX\s*(\d+)-byte hole", text))
            tail = sum(int(x) for x in re.findall(r"/\* XXX\s*(\d+)-byte padding", text))
            summary.append((name, ", ".join(same), size or "?",
                            "%d in holes, %d at the tail" % (holes, tail)))
    print("summary: struct, builds, total size in bytes, padding as gdb marks it (members of nested structs included)")
    for row in summary:
        print(("  %-34s %-22s %10s  %s" % row).rstrip())


if __name__ == "__main__":
    main(sys.argv[1:])
