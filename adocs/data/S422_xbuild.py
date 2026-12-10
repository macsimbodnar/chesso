#!/usr/bin/env python3
"""S422: compile one source with the exact command a configured CMake build
records for tests/test_tuner_gradient.cpp, and link it to that build's trace
library. adocs/data/S407_v2_xbuild.py's method, for any source that includes
the test file (adocs/data/S422_probe.cpp).

    S422_xbuild.py <build dir> <source> <output binary>

The recorded command with three changes and no others: -Werror dropped, its
own -c, -o and source dropped, and <source> compiled in their place. The link
is the compile's own driver with its -O, -g, -m, -f and -stdlib flags, the
object, <build dir>/src/libchesso_engine_trace.a and -pthread. Prints both
commands; the exit status is the first failing one's.
"""

import json
import shlex
import subprocess
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    build, source, out = (Path(a).resolve() for a in sys.argv[1:])
    entry = None
    for c in json.loads((build / "compile_commands.json").read_text()):
        if c["file"].endswith("tests/test_tuner_gradient.cpp"):
            entry = c
    if entry is None:
        raise SystemExit(f"S422-XBUILD-FAILED: no test unit in {build}")
    args = entry.get("arguments") or shlex.split(entry["command"])
    kept, skip = [], False
    for a in args:
        if skip:
            skip = False
            continue
        if a in ("-o", "-c"):
            skip = True
            continue
        if a == "-Werror" or a.endswith((".cpp", ".cc")):
            continue
        kept.append(a)

    out.parent.mkdir(parents=True, exist_ok=True)
    obj = out.with_suffix(".o")
    compile_cmd = kept + ["-c", str(source), "-o", str(obj)]
    print("compile: " + shlex.join(compile_cmd), flush=True)
    rc = subprocess.run(compile_cmd, cwd=entry["directory"]).returncode
    if rc != 0:
        return rc
    flags = [a for a in kept[1:] if a.startswith(("-O", "-g", "-m", "-f", "-stdlib"))]
    link_cmd = ([kept[0]] + flags +
                [str(obj), "-o", str(out), str(build / "src/libchesso_engine_trace.a"), "-pthread"])
    print("link: " + shlex.join(link_cmd), flush=True)
    return subprocess.run(link_cmd, cwd=entry["directory"]).returncode


if __name__ == "__main__":
    sys.exit(main())
