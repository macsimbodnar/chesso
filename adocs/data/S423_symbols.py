#!/usr/bin/env python3
"""S423: the symbols of the engine library that the engine never reaches, and
which of them the tests and the tools use.

    python3 -I -B adocs/data/S423_symbols.py RELEASE GC TUNEGC DEBUGGC SCRATCH

RELEASE is this checkout's Release build directory with every target built (the
engine library, the tests and the tools); GC is a second build directory of the
same sources configured with

    -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE='-O0 -DNDEBUG'
    -DCMAKE_CXX_FLAGS='-ffunction-sections -fdata-sections'

with the `chesso` target built; SCRATCH a directory for the link outputs.

What the engine reaches. GC's objects of chesso_engine and chesso's main.o are
linked again here, as objects and not through the archive, with
`-Wl,--gc-sections -Wl,--print-gc-sections`: every function and every datum sits
in a section of its own, and the linker keeps a section only when something it
keeps refers to it, starting from main and the static constructors. At -O0 g++
inlines no call but those marked always_inline (the four `eval_add_piece` and
`eval_remove_piece` hooks of eval_tables.hpp, all engine hooks), so a
function the engine calls is a kept section and not an inlined copy. A symbol
is "not reached" when the section `readelf -s` places it in is one the linker
removed. Templates are counted per instantiation.

Who else uses one. `nm -u` over every object of RELEASE's tests/ and tools/
(the `CMakeFiles/*.dir/` objects of each target) lists the symbols each refers
to and does not define; a not-reached symbol of external linkage that a test or
tool object names is used by that test or tool. A not-reached symbol with
internal linkage (`static`, an anonymous namespace) cannot be named from
outside its unit: it is reached only through other not-reached code, or not at
all. A not-reached symbol of external linkage that no test or tool names has
"no outside user": dead, or called only by other not-reached code of its own
unit (the SAN writer's helpers). Bytes are the release (-O3)
symbol's size from RELEASE's engine objects, `inlined` when -O3 emitted no
such symbol.

Three uses a release reference count does not see, and how each is read here.

- Tune code. `CHESSO_TUNE=ON` compiles the setoption rows of the search
  parameters, which name functions the release build does not. TUNEGC is
  GC's configuration with `-DCHESSO_TUNE=ON` added, linked the same way. A
  symbol the tune link keeps is "tune build names it".
- Debug code. `assert`, `#ifndef NDEBUG` blocks and the LOG_* lines name
  functions the release build drops. DEBUGGC is a third build directory of
  the same sources configured with

      -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_FLAGS_DEBUG=-O0
      -DCMAKE_CXX_FLAGS='-ffunction-sections -fdata-sections'

  (asserts on), its `chesso` target built, and linked the same way. A
  symbol the Debug link keeps is "Debug code names it".
- A value the compiler folds. A `const` or `constexpr` object with a
  constant initializer is read at compile time, even at -O0, and leaves no
  reference: `CHESSO_PROJECT_SEED` is one. So every word occurrence of a
  not-reached symbol's name in the code of `src/` at the build's commit
  (comments and literals blanked by S423_lines.py's scanner, `git show`) that
  is not a declaration of it is a use site; a use site outside every
  function body, or inside the body of a function the release link keeps,
  makes the symbol "engine reads its value" (an object) or "engine names it"
  (a function declared constexpr or consteval: a call the compiler may
  evaluate at compile time). Any other function is not read this way: a call
  to it is a reference at -O0, and its name is shared by overloads the link
  does not tell apart. A use site inside a function the link removes does not
  count, unless it is read at compile time: inside the body of a constexpr,
  consteval or template function, which the link removes once folded, or on
  a line that is a constant expression's (a static_assert, a constexpr
  declaration, `if constexpr`, an array bound). `outpost_score`, read by the
  constexpr `outpost_part_live`, is one; S423's second review found it. The enclosing function is S423_lines.py's brace matching; a body in
  a `.cpp` is matched by name against the functions its own unit keeps, a
  body in a header against every unit's. A file-local symbol (`static`, an
  anonymous namespace, a header's `static constexpr` table copied into each
  unit) is read only by its own unit: a site in another `.cpp` does not count,
  and a header body counts only when its own unit keeps it. Constructors are not read this way:
  their name is their type's, which every declaration of a variable spells.

What the census still cannot see.

- A build it does not link: `chesso_engine_trace` (the eval-trace library the
  tests link), the sanitizer, PGO and macOS builds. A symbol only their own
  code names is listed as not reached; the tests' link catches the trace
  library's, the others are not read.
- Matching by name errs on the side of keeping: two objects of one name in
  two units, an object named inside a kept overload of a removed function, or
  one named in a macro body all count as read.
- A symbol with no section of its own: an inline function or a template no
  unit emits out of line is not listed at all.
- A test or tool that reaches engine code through an inline header function
  is counted by the out-of-line symbols that function names, not by the
  function itself.

Prints the sources' commit as RELEASE's generated build-info header names it,
then every not-reached symbol by unit with its class and users, then the totals
by unit and by class, then the three symbols the S423 review named.
"""
import collections
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from S423_lines import functions, scan  # noqa: E402


def run(*cmd):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True)


def objects(directory):
    out = []
    for root, _dirs, files in os.walk(directory):
        out += [os.path.join(root, f) for f in files if f.endswith(".o")]
    return sorted(out)


def sections_of_symbols(obj):
    """{symbol: (section name, binding, type)} for the defined symbols of obj."""
    sections = {}
    for line in run("readelf", "-SW", obj).stdout.split("\n"):
        m = re.match(r"\s*\[\s*(\d+)\]\s+(\S+)", line)
        if m:
            sections[m.group(1)] = m.group(2)
    out = {}
    for line in run("readelf", "-sW", obj).stdout.split("\n"):
        parts = line.split()
        if len(parts) < 8 or not parts[0].endswith(":"):
            continue
        _num, _value, _size, typ, bind, _vis, ndx, name = parts[:8]
        if typ not in ("FUNC", "OBJECT") or not ndx.isdigit():
            continue
        out[name] = (sections.get(ndx, "?"), bind, typ)
    return out


def demangle(names):
    names = list(names)
    if not names:
        return {}
    r = subprocess.run(["c++filt"], input="\n".join(names), stdout=subprocess.PIPE, text=True, check=True)
    return dict(zip(names, r.stdout.split("\n")))


def gc_link(build, scratch, label):
    """Link BUILD's engine objects and main.o with --gc-sections; return
    (engine objects, {object: removed sections})."""
    engine_dir = os.path.join(build, "src", "CMakeFiles", "chesso_engine.dir")
    objs = [o for o in objects(engine_dir) if not o.endswith(".S.o")]
    asm = [o for o in objects(engine_dir) if o.endswith(".S.o")]
    main_o = os.path.join(build, "src", "CMakeFiles", "chesso.dir", "main.cpp.o")
    os.makedirs(scratch, exist_ok=True)
    link = subprocess.run(["c++", "-O0", main_o] + objs + asm +
                          ["-o", os.path.join(scratch, "chesso_" + label), "-Wl,--gc-sections",
                           "-Wl,--print-gc-sections"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if link.returncode != 0:
        raise SystemExit("%s link failed:\n%s" % (label, link.stderr))
    removed = collections.defaultdict(set)
    for line in link.stderr.split("\n"):
        m = re.search(r"removing unused section '([^']+)' in file '([^']+)'", line)
        if m:
            removed[os.path.abspath(m.group(2))].add(m.group(1))
    return objs + asm, removed


def kept_symbols(objs, removed):
    """(unit, mangled name) of each symbol defined in a section the link kept.
    A file-local symbol is one per unit, so it is matched per unit."""
    out = set()
    for obj in objs:
        gone = removed.get(obj, set())
        unit = os.path.basename(obj).replace(".o", "")
        for name, (section, _bind, _typ) in sections_of_symbols(obj).items():
            if section not in gone:
                out.add((unit, name))
    return out


def base_name(demangled):
    """`ns::f<int>(int)` -> `f`: the word a use site in the source spells."""
    text = demangled.replace("(anonymous namespace)::", "")
    depth, cut = 0, len(text)
    for k, ch in enumerate(text):
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        elif ch == "(" and depth == 0:
            cut = k
            break
    text = re.sub(r"<[^<>]*>", "", re.sub(r"<[^<>]*>", "", text[:cut]))
    text = re.sub(r"\[abi:[^\]]*\]", "", text)
    return text.split("::")[-1].strip()


DECL_PREFIX = re.compile(r"\s*((extern|static|inline|constexpr|const|volatile|thread_local|unsigned|signed|struct)\s+"
                         r"|[A-Za-z_][\w:]*(<[^;=(){}]*>)?\s*[*&]?\s+)+")
KEYWORDS = ("return", "case", "else", "do", "throw", "sizeof", "co_return")


def constexpr_function(name, sources):
    """True when some line of src/ declares a function NAME constexpr or consteval."""
    decl = re.compile(r"\b(constexpr|consteval)\b[^;{}]*\b%s\s*\(" % re.escape(name))
    return any(decl.search(line) for code_lines, _spans in sources.values() for line in code_lines)


COMPILE_TIME_HEAD = re.compile(r"\b(constexpr|consteval|template)\b")


def head_text(code_lines, start):
    """A function's head: its lines from START (1-based) to the first `{`."""
    out = []
    for line in code_lines[start - 1:]:
        out.append(line)
        if "{" in line:
            break
    return " ".join(out)


def use_sites(name, sources):
    """[(path, line, enclosing function or None, read at compile time)] of each
    non-declaring use. A use is read at compile time when its innermost
    enclosing function's head says constexpr, consteval or template, or when
    its line is a constant expression's: a static_assert, a constexpr or
    consteval declaration or `if constexpr`, or an array bound or subscript."""
    out = []
    word = re.compile(r"\b%s\b" % re.escape(name))
    for path, (code_lines, spans) in sources.items():
        for k, line in enumerate(code_lines):
            for m in word.finditer(line):
                prefix, suffix = line[:m.start()], line[m.end():]
                last = prefix.split()[-1] if prefix.split() else ""
                declares = (DECL_PREFIX.fullmatch(prefix) is not None and last not in KEYWORDS
                            and re.match(r"\s*(\[|=|;|\{|,|\()", suffix) is not None)
                if declares:
                    continue
                inside = [(a, f) for a, b, f in spans if a <= k + 1 <= b]
                head = head_text(code_lines, inside[-1][0]) if inside else ""
                constant = (COMPILE_TIME_HEAD.search(head) is not None
                            or re.search(r"\b(static_assert|constexpr|consteval)\b", line) is not None
                            or re.search(r"\[[^\]]*$", prefix) is not None)
                out.append((path, k + 1, inside[-1][1] if inside else None, constant))
    return out


def main(argv):
    if len(argv) != 5:
        raise SystemExit(__doc__)
    release, gc, tunegc, debuggc, scratch = (os.path.abspath(a) for a in argv)
    info = os.path.join(release, "generated", "chesso_build_info.hpp")
    with open(info) as handle:
        stamp = re.search(r'COMMIT\s+"([^"]*)"', handle.read())
    rev = stamp.group(1) if stamp else "?"
    print("sources at %s (RELEASE's build-info header)" % rev)
    # A build of a tree dirty outside src/ is stamped -dirty; its src/ must be the commit's.
    rev = rev[:-len("-dirty")] if rev.endswith("-dirty") else rev
    if subprocess.run(["git", "diff", "--quiet", rev, "--", "src/"]).returncode != 0:
        raise SystemExit("src/ in the working tree differs from %s; the census reads src/ at it" % rev)

    gc_all, removed = gc_link(gc, scratch, "gc")
    gc_objs = [o for o in gc_all if not o.endswith(".S.o")]
    print("linked %d engine objects and main.o at -O0 with --gc-sections: %d sections removed" % (
        len(gc_all), sum(len(v) for v in removed.values())))
    tune_all, tune_removed = gc_link(tunegc, scratch, "tune")
    tune_kept = kept_symbols(tune_all, tune_removed)
    tune_global = {name for _unit, name in tune_kept}
    print("linked the tune build's %d engine objects and main.o the same way: %d sections removed" % (
        len(tune_all), sum(len(v) for v in tune_removed.values())))
    dbg_all, dbg_removed = gc_link(debuggc, scratch, "debug")
    debug_kept = kept_symbols(dbg_all, dbg_removed)
    print("linked the Debug build's %d engine objects and main.o the same way: %d sections removed" % (
        len(dbg_all), sum(len(v) for v in dbg_removed.values())))
    release_kept = kept_symbols(gc_all, removed)
    plain = demangle({name for _unit, name in release_kept})
    kept_bases = collections.defaultdict(set)  # unit -> base names of kept functions
    for unit, name in release_kept:
        kept_bases[unit].add(base_name(plain[name]))
    debug_global = {name for _unit, name in debug_kept}

    sources = {}
    listing = subprocess.run(["git", "ls-tree", "-r", "--name-only", rev, "src/"], check=True,
                             stdout=subprocess.PIPE, text=True).stdout.split()
    for path in listing:
        if not path.endswith((".cpp", ".hpp", ".h")):
            continue
        text = subprocess.run(["git", "show", "%s:%s" % (rev, path)], check=True,
                              stdout=subprocess.PIPE, text=True).stdout
        code = scan(text)[1]
        sources[path] = (code.split("\n"), functions(code))

    rel_engine = os.path.join(release, "src", "CMakeFiles", "chesso_engine.dir")
    sizes = {}
    for obj in objects(rel_engine):
        for line in run("nm", "-S", "--defined-only", obj).stdout.split("\n"):
            parts = line.split()
            if len(parts) == 4:
                sizes[(os.path.basename(obj), parts[3])] = int(parts[1], 16)

    users = collections.defaultdict(set)
    for part in ("tests", "tools"):
        for obj in objects(os.path.join(release, part)):
            target = os.path.basename(os.path.dirname(obj)).replace(".dir", "")
            if "/CMakeFiles/" not in obj:
                continue
            for line in run("nm", "-u", obj).stdout.split("\n"):
                parts = line.split()
                if len(parts) == 2:
                    users[parts[1]].add((part, target))

    rows = []
    for obj in gc_objs:
        unit = os.path.basename(obj).replace(".o", "")
        gone = removed.get(obj, set())
        for name, (section, bind, typ) in sections_of_symbols(obj).items():
            if section not in gone or section.startswith(".debug"):
                continue
            if name.startswith(("_ZTS", "_ZTI", "_ZTV", "_ZZ", "__")) or name.startswith("."):
                continue
            used = users.get(name, set()) if bind != "LOCAL" else set()
            tests = sorted({t for p, t in used if p == "tests"})
            tools = sorted({t for p, t in used if p == "tools"})
            size = sizes.get((os.path.basename(obj), name))
            rows.append((unit, name, typ, bind, tests, tools, size))
    names = demangle(r[1] for r in rows)
    print()
    print("not reached by the engine, by unit: kind binding bytes(-O3) symbol -- users")
    by = collections.defaultdict(lambda: collections.Counter())
    checked = {}
    for unit, name, typ, bind, tests, tools, size in sorted(rows, key=lambda r: (r[0], names[r[1]])):
        base = base_name(names[name])
        scope = names[name].replace("(anonymous namespace)::", "").split("(")[0].split("::")
        constructor = len(scope) > 1 and base in (scope[-2], "~" + scope[-2])

        def kept_body(site):
            path, _line, function, constant = site
            if bind == "LOCAL" and path.endswith(".cpp") and path[4:] != unit:
                return False
            if function is None or constant:
                return True
            units = ([path[4:]] if path.endswith(".cpp") else [unit] if bind == "LOCAL" else list(kept_bases))
            return any(base_name(function) in kept_bases[u] for u in units)
        folds = typ == "OBJECT" or (not constructor and constexpr_function(base, sources))
        engine_sites = [site for site in use_sites(base, sources) if kept_body(site)] if folds else []
        if (unit, name) in tune_kept or (bind != "LOCAL" and name in tune_global):
            use = "tune build names it"
        elif (unit, name) in debug_kept or (bind != "LOCAL" and name in debug_global):
            use = "Debug code names it"
        elif engine_sites:
            use = "engine reads its value" if typ == "OBJECT" else "engine names it"
        else:
            use = ("tests+tools" if tests and tools else "tests" if tests else "tools" if tools
                   else "internal" if bind == "LOCAL" else "no outside user")
        checked[base_name(names[name])] = (use, engine_sites[:3])
        by[unit][use] += 1
        by[unit][use + " bytes"] += size or 0
        who = []
        if tests:
            who.append("tests %d: %s" % (len(tests), " ".join(tests[:6]) + (" ..." if len(tests) > 6 else "")))
        if tools:
            who.append("tools %d: %s" % (len(tools), " ".join(tools)))
        print("  %-22s %-4s %-6s %8s  %s -- %s%s" % (
            unit, typ[:4].lower(), bind.lower(), size if size is not None else "inlined",
            names[name], use, (" -- " + "; ".join(who)) if who else ""))
    print()
    kinds = ("tune build names it", "Debug code names it", "engine reads its value", "engine names it", "tests", "tools",
             "tests+tools", "no outside user", "internal")
    print("totals by unit: symbols (release bytes) used by %s" % ", ".join(kinds))
    total = collections.Counter()
    for unit in sorted(by):
        print("  %-22s %s" % (unit, "  ".join("%s %d (%d)" % (k, by[unit][k], by[unit][k + " bytes"])
                                               for k in kinds)))
        total.update(by[unit])
    print("  %-22s %s" % ("TOTAL", "  ".join("%s %d (%d)" % (k, total[k], total[k + " bytes"]) for k in kinds)))

    print()
    print("the four the S423 reviews named, as classed here:")
    for want in ("CHESSO_PROJECT_SEED", "gen_masks", "print_move", "outpost_score"):
        use, sites = checked.get(want, ("reached by the release link", []))
        print("  %-22s %s%s" % (want, use, (" -- use sites " + ", ".join(
            "%s:%d in %s" % (p, k, f or "no function") for p, k, f, _c in sites)) if sites else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
