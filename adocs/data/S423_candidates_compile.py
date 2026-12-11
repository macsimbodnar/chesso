#!/usr/bin/env python3
"""S423: does each of S446's candidates compile away? For every candidate row
of S423_symbols.txt (a not-reached symbol named by tests, tools or no outside
user), its definition is blanked in a copy of its file and the engine units
that see that file are compiled with the release build's own commands.

    python3 -I -B adocs/data/S423_candidates_compile.py SYMBOLS BUILD CLONE SCRATCH [--jobs N]
            [--control UNIT:KIND:NAME ...]

SYMBOLS is adocs/data/S423_symbols.txt; BUILD the Release build directory whose
compile_commands.json gives each unit's command; CLONE a scratch clone of the
commit the census read, whose src/ is the one edited (never a real checkout);
SCRATCH an empty directory for the edited copies and the objects. Each
`--control` names a symbol that is not a candidate, checked the same way and
printed apart: `evaluation.cpp:obje:outpost_score`, which S423's second review
found the engine reads at compile time, is the check seen red.

Why. The census classes a symbol by what a link keeps and by where its name is
read; S423's second review found a value read at compile time it missed
(`outpost_score`, inside a constexpr function the link removes). This check
does not depend on knowing where such reads hide: a definition the engine
needs at compile time fails the compile without it.

How. The definition is found by S423_lines.py's brace matching: a function by
its name and its parameter count (the demangled signature's), an object by a
declaration with an initializer. Its lines are blanked, the line count kept.
A definition in a `.cpp` changes that unit's text alone, so that unit is
compiled; a definition in a header is compiled in every engine unit whose
dependency file (`*.o.d`) names the header. Each compile is the release
command of chesso_engine with the source path and the include path pointed at
a copy of CLONE's src/ sources under SCRATCH that holds the edited file. A failed compile is tried again with
`-Wno-error`: a candidate that compiles then failed only on a warning about
code left unused, and the warning names it. A compile that fails inside the
body of another candidate of the same file (a helper declared only by its
definition, called only by that candidate) is tried again with that caller
blanked too, up to three callers deep: the helper then moves with its caller.

What it cannot see: a link. A function the engine calls compiles without its
definition and fails only at the link; the census's three links and S446's
accept (2) read that. Nor does it read the tune or the Debug build's compile.

Prints the clone's commit, then one line per candidate -- "compiles without
it", "compiles only with -Wno-error: <warnings>", or "does not compile:
<first error>" -- then the counts.
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from S423_lines import functions, scan  # noqa: E402

CANDIDATE = ("tests", "tools", "tests+tools", "no outside user")
ROW = re.compile(r"  (\S+\.cpp) +(obje|func) (global|local) +(\S+)  (.*?) -- (tests\+tools|tests|tools|no outside user)(?: -- .*)?$")


def candidates(path):
    out, seen = [], set()
    for line in open(path):
        m = ROW.match(line.rstrip("\n"))
        if not m:
            continue
        unit, kind, _bind, _size, name, use = m.groups()
        if (unit, name) in seen:
            continue
        seen.add((unit, name))
        out.append((unit, kind, name, use))
    return out


def plain_name(demangled):
    text = demangled.replace("(anonymous namespace)::", "")
    text = re.sub(r"\[abi:[^\]]*\]", "", text)
    depth, cut = 0, len(text)
    for k, ch in enumerate(text):
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        elif ch == "(" and depth == 0:
            cut = k
            break
    return text[:cut].strip(), text[cut:]


def top_level_args(text):
    """Number of arguments in the first balanced parenthesis group of TEXT."""
    start = text.find("(")
    if start < 0:
        return None
    depth, commas, body = 0, 0, ""
    for ch in text[start:]:
        if ch in "(<[{":
            depth += 1
        elif ch in ")>]}":
            depth -= 1
            if depth == 0:
                break
        elif ch == "," and depth == 1:
            commas += 1
        if depth >= 1:
            body += ch
    inner = body[1:].strip()
    return 0 if inner in ("", "void") else commas + 1


def find_function(code, qualified, signature):
    lines = code.split("\n")
    base = qualified.split("::")[-1]
    want = top_level_args(signature)
    hits = []
    for start, end, name in functions(code):
        if name.split("::")[-1] != base:
            continue
        if "::" in qualified and "::" in name and name != qualified:
            continue
        head = " ".join(lines[start - 1:end])
        head = head[head.find(base):]
        if top_level_args(head) == want:
            hits.append((start, end))
    return hits


def find_object(code, name):
    lines = code.split("\n")
    decl = re.compile(r"^[A-Za-z_][\w:<>,\s*&]*\b%s\s*(\[[^\]]*\]\s*)*(=|\{)" % re.escape(name))
    for k, line in enumerate(lines):
        if decl.match(line.strip()) and not line.startswith((" ", "\t")):
            end = k
            while ";" not in lines[end]:
                end += 1
            return [(k + 1, end + 1)]
    return []


def blank(text, spans):
    lines = text.split("\n")
    for start, end in spans:
        for k in range(start - 1, end):
            lines[k] = ""
    return "\n".join(lines)


def compile_one(command, directory, source, out):
    cmd = re.sub(r"-o \S+", "-o " + out, command)
    cmd = re.sub(r"-c \S+", "-c " + source, cmd)
    first = subprocess.run(cmd, shell=True, cwd=directory, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True)
    if first.returncode == 0:
        return "ok", ""
    again = subprocess.run(cmd + " -Wno-error", shell=True, cwd=directory, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True)
    if again.returncode == 0:
        warnings = sorted(set(re.findall(r"\[-W([\w-]+)\]", first.stdout)))
        return "warn", " ".join("-W" + w for w in warnings)
    errors = [l for l in first.stdout.split("\n") if " error: " in l]
    return "error", (errors[0] if errors else first.stdout.strip().split("\n")[-1])


def main(argv):
    jobs, controls = 4, []
    while "--jobs" in argv or "--control" in argv:
        k = argv.index("--jobs") if "--jobs" in argv else argv.index("--control")
        if argv[k] == "--jobs":
            jobs = int(argv[k + 1])
        else:
            controls.append(tuple(argv[k + 1].split(":", 2)) + ("control",))
        argv = argv[:k] + argv[k + 2:]
    if len(argv) != 4:
        raise SystemExit(__doc__)
    symbols, build, clone, scratch = (os.path.abspath(a) for a in argv)
    rev = subprocess.run(["git", "-C", clone, "rev-parse", "HEAD"], check=True,
                         stdout=subprocess.PIPE, text=True).stdout.strip()
    print("clone at %s; candidates from %s" % (rev, os.path.relpath(symbols)))
    commands = {}
    for entry in json.load(open(os.path.join(build, "compile_commands.json"))):
        if "/chesso_engine.dir/" in entry["command"] and entry["file"].endswith(".cpp"):
            commands[os.path.basename(entry["file"])] = (entry["command"], entry["directory"])
    real_src = os.path.dirname(next(iter(commands.values()))[0].split(" -c ")[-1].strip())
    engine_dir = os.path.join(build, "src", "CMakeFiles", "chesso_engine.dir")

    def includers(header):
        out = []
        for unit in commands:
            with open(os.path.join(engine_dir, unit + ".o.d")) as handle:
                if re.search(r"(^|\s)%s(\s|\\|$)" % re.escape(os.path.join(real_src, header)), handle.read()):
                    out.append(unit)
        return sorted(out)

    work = []
    for n, (unit, kind, name, use) in enumerate(candidates(symbols) + controls):
        qualified, signature = plain_name(name)
        where, spans = None, []
        files = [unit] + sorted(f for f in os.listdir(os.path.join(clone, "src")) if f.endswith(".hpp"))
        for rel in files:
            text = open(os.path.join(clone, "src", rel)).read()
            code = scan(text)[1]
            spans = find_object(code, qualified) if kind == "obje" else find_function(code, qualified, signature)
            if spans:
                where = rel
                break
        work.append((n, unit, name, use, where, spans))

    located = {(w[1], w[2]): w for w in work}

    def run(item):
        n, unit, name, use, where, spans = item
        if where is None:
            return n, "not found", "no definition matched in %s or a header" % unit, []
        if len(spans) != 1:
            return n, "not found", "%d definitions matched in %s" % (len(spans), where), []
        state, detail, info = attempt(n, where, list(spans), "")
        with_callers = []
        while state == "error" and len(with_callers) < 3:
            caller = failing_caller(where, detail)
            if caller is None or caller[0] in with_callers:
                break
            with_callers.append(caller[0])
            spans = spans + [caller[1]]
            state, detail, info = attempt(n, where, spans, "x%d" % len(with_callers))
        if with_callers and state != "error":
            return n, "with " + ", ".join(with_callers), detail, info
        return n, state, detail, info

    def failing_caller(where, detail):
        """(name, span) of the candidate whose body holds the first error's line."""
        m = re.search(r"(?:^|[\s/])%s:(\d+):\d+: error: " % re.escape(where), detail)
        if not m:
            return None
        line = int(m.group(1))
        for (u, other), w in located.items():
            if u == where and w[4] == where and len(w[5]) == 1 and w[5][0][0] <= line <= w[5][0][1]:
                return other, w[5][0]
        return None

    def attempt(n, where, spans, tag):
        text = open(os.path.join(clone, "src", where)).read()
        units = [where] if where.endswith(".cpp") else includers(where)
        # A whole copy of src/'s sources, so that a quoted include finds the
        # edited file whichever directory it is searched from.
        directory = os.path.join(scratch, "c%03d%s" % (n, tag))
        os.makedirs(directory, exist_ok=True)
        for rel in os.listdir(os.path.join(clone, "src")):
            if rel.endswith((".cpp", ".hpp", ".h")):
                with open(os.path.join(clone, "src", rel)) as handle:
                    body = handle.read()
                with open(os.path.join(directory, rel), "w") as handle:
                    handle.write(blank(text, spans) if rel == where else body)
        results = []
        for u in units:
            command, cwd = commands[u]
            command = command.replace("-I" + real_src + " ", "-I" + directory + " ")
            state, detail = compile_one(command, cwd, os.path.join(directory, u), os.path.join(directory, u + ".o"))
            results.append((u, state, detail.replace(directory + "/", "")))
        worst = "error" if any(r[1] == "error" for r in results) else "warn" if any(
            r[1] == "warn" for r in results) else "ok"
        detail = "; ".join("%s: %s" % (u, d) for u, s, d in results if s == worst and d)
        return worst, detail, ["%s %s-%s" % (where, spans[0][0], spans[0][1])] + [u for u, _s, _d in results]

    done = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        for n, state, detail, info in pool.map(run, work):
            done[n] = (state, detail, info)
    counts = {}
    for n, unit, name, use, _where, _spans in work:
        state, detail, info = done[n]
        if use == "control":
            continue
        counts[state] = counts.get(state, 0) + 1
        verdict = {"ok": "compiles without it", "warn": "compiles only with -Wno-error: " + detail,
                   "error": "does not compile: " + detail, "not found": "not checked: " + detail}.get(
                       state, "compiles only without its caller too, a candidate: " + state[5:])
        if state.startswith("with "):
            counts["with"] = counts.get("with", 0) + 1
        print("  %-16s %-15s %s [%s] -- %s" % (unit, use, name, ", ".join(info), verdict))
    print()
    for n, unit, name, use, _where, _spans in work:
        state, detail, info = done[n]
        if use == "control":
            print("  control %s %s [%s] -- %s" % (unit, name, ", ".join(info), {
                "ok": "compiles without it", "error": "does not compile: " + detail}.get(state, state + ": " + detail)))
    work = [w for w in work if w[3] != "control"]
    print("candidates %d: compiles without it %d, only without its candidate caller too %d, only with -Wno-error %d, "
          "does not compile %d, not checked %d" % (
              len(work), counts.get("ok", 0), counts.get("with", 0), counts.get("warn", 0), counts.get("error", 0),
              counts.get("not found", 0)))


if __name__ == "__main__":
    main(sys.argv[1:])
