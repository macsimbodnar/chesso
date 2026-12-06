#!/usr/bin/env python3
"""S407 v2: compile one unit with the exact command a configured CMake build
records for it, optionally against an overlay of tools/ and with extra flags,
and link it to that build's trace library.

    S407_v2_xbuild.py <tree> <build dir> <out dir> <unit> [--overlay DIR]
                      [--flag F ...] [--no-link]

<unit> is test (tests/test_tuner_gradient.cpp, linked to <out>/test),
probe (adocs/data/S407_probe.cpp of this checkout, compiled with the test's
command so it includes the tree's own test file, linked to <out>/probe),
pair (adocs/data/S407_v2_pair.cpp the same way, linked to <out>/pair) or
tuner (tools/tuner.cpp with the tuner's own command; object only). The
command is the build's compile_commands.json entry with three changes and no
others: -Werror dropped (an overlay's helper is unused in some edits), the
-I that names <tree>/tools replaced by <overlay>/tools when an overlay is
given, and each --flag appended last, so it wins over an earlier setting.
CHESSO_SOURCE_DIR stays the tree's, so the unit reads the tree's fixtures.
The link is the compile's own driver with its -O, -g, -m, -f and -stdlib
flags, the object, <build dir>/src/libchesso_engine_trace.a and -pthread.
Prints both commands; the exit status is the first failing one's.
"""

import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def entry(build, suffix):
    for c in json.loads((build / "compile_commands.json").read_text()):
        if c["file"].endswith(suffix):
            args = c.get("arguments") or shlex.split(c["command"])
            return args, c["directory"]
    raise SystemExit(f"S407-XBUILD-FAILED: no {suffix} in {build}/compile_commands.json")


def strip_io(args):
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
            continue
        if a in ("-o", "-c"):
            skip = True
            continue
        if a == "-Werror":
            continue
        out.append(a)
    return out


def main():
    argv = sys.argv[1:]
    if len(argv) < 4:
        raise SystemExit(__doc__)
    tree, build, out, unit = (Path(argv[0]).resolve(), Path(argv[1]).resolve(),
                              Path(argv[2]).resolve(), argv[3])
    overlay, flags, link = None, [], True
    rest = argv[4:]
    while rest:
        a = rest.pop(0)
        if a == "--overlay":
            overlay = Path(rest.pop(0)).resolve()
        elif a == "--flag":
            flags.append(rest.pop(0))
        elif a == "--no-link":
            link = False
        else:
            raise SystemExit(f"S407-XBUILD-FAILED: unknown argument {a}")

    if unit in ("test", "probe", "pair"):
        args, cwd = entry(build, "tests/test_tuner_gradient.cpp")
        source = {"test": tree / "tests/test_tuner_gradient.cpp",
                  "probe": HERE / "S407_probe.cpp",
                  "pair": HERE / "S407_v2_pair.cpp"}[unit]
    elif unit == "tuner":
        # tools/tuner.cpp includes its headers by quotes from its own
        # directory, which no -I precedes, so with an overlay the overlay's
        # own copy of tuner.cpp is the one compiled.
        args, cwd = entry(build, "tools/tuner.cpp")
        source = (overlay or tree) / "tools/tuner.cpp"
        link = False
    else:
        raise SystemExit(f"S407-XBUILD-FAILED: unknown unit {unit}")

    args = strip_io(args)
    # The recorded command names its own source last; ours replaces it.
    args = [a for a in args if not a.endswith((".cpp", ".cc"))]
    tools = os.path.realpath(tree / "tools")
    if overlay is not None:
        swapped = 0
        for i, a in enumerate(args):
            if a.startswith("-I") and os.path.realpath(a[2:]) == tools:
                args[i] = "-I" + str(overlay / "tools")
                swapped += 1
        if swapped != (0 if unit == "tuner" else 1):
            raise SystemExit(f"S407-XBUILD-FAILED: {swapped} -I name {tools}")
    args += flags

    out.mkdir(parents=True, exist_ok=True)
    obj = out / f"{unit}.o"
    compile_cmd = ["nice", "-n", "19"] + args + ["-c", str(source), "-o", str(obj)]
    print("compile: " + shlex.join(compile_cmd[3:]), flush=True)
    rc = subprocess.run(compile_cmd, cwd=cwd).returncode
    if rc != 0 or not link:
        return rc

    keep = [a for a in args[1:]
            if a.startswith(("-O", "-g", "-m", "-f", "-stdlib"))]
    library = build / "src/libchesso_engine_trace.a"
    link_cmd = (["nice", "-n", "19", args[0]] + keep +
                [str(obj), "-o", str(out / unit), str(library), "-pthread"])
    print("link: " + shlex.join(link_cmd[3:]), flush=True)
    return subprocess.run(link_cmd, cwd=cwd).returncode


if __name__ == "__main__":
    sys.exit(main())
