#!/usr/bin/env python3
"""Statements in the manuals that a script can hold against the tree. S433.

DOCS asks that a statement about a flag, a default or a path be traced to the
code that produces it (DEC-017). S419 found seven false among 31 checked by
hand. This reads `DEV_MANUAL.md`, `MANUAL.md`, `TOOLCHAIN.md` and
`adocs/specs.md` but its "Open items" section (S386's), finds every statement
of four forms and checks each against the tree:

  FLAG    a flag in a fenced command, `tools/x.py --out f`: the program is a
          tracked file, or `build*/<dir>/<name>` built from `<dir>/<name>.cpp`
          (`build*/src/chesso` from `src/*.cpp`), and the flag, `=value`
          dropped, occurs in that source as a string literal (`"--out"`,
          `'--out='`) or, in a shell script, as a case pattern (`--fast)`). A
          comment or a usage line naming it does not count: `tools/datagen.cpp`
          names `--allow-tactical` in comments only, and refuses it. A program path
          under a tracked top-level directory that names no tracked file is
          false too. Wrappers (`nohup`, `nice -n N`, `taskset -c N`, `env`,
          `setsid -w`, `timeout N`, `time`, `exec`), interpreters (`python3`,
          any `.../python`, `bash`, with their own options), `VAR=value`
          prefixes and `cd dir &&` are stepped over; a line ending in `\\`
          joins the next.
  PATH    a backticked repository path outside fences, `src/eval_tables.hpp`:
          a word in a code span that holds a `/` and whose first component is
          a tracked top-level entry is a tracked file or directory. `./` and a
          `:line` suffix are dropped.
  VAR     a script variable's stated default, "`REF` defaults to `HEAD`",
          "`BUILD` (default `build/`)", "`FIT_OUT`, by default `x`", and
          "`RELAY_PYTHON` names the python, `~/.venv/...` by default" (not
          after "under", "in" or "below", which name a place): the value
          equals the `${VAR:-default}` of the nearest repository script named
          before it in its section (prose or fence) that has one, else of the
          one script that has one. The root variables (`$root`, `$repo`,
          `$main`, `$TUNING`), a `$name` and a `<placeholder>` are wildcards
          for each other, `~/` is `$HOME/`, and a trailing `/` is dropped; a
          default that is a
          bare `$name` is read through that name's one assignment, and a
          `$(cmd ...)` default is stated by naming `cmd`. Not read: a default
          stated apart from its variable's name, as `DEV_MANUAL.md` states
          `TC` and `HASH`'s, "The defaults -- `8+0.08` and `16` MB --".
  OPTION  a UCI option's stated default: an `option name <N> type ...` line,
          fenced or not, against the line of the same name; a row of
          `MANUAL.md`'s option table, `| `Hash` | spin | 16 | 1 to 4096 |`;
          and "`OwnBook` (check, default false)", "`Hash` at its default 16",
          "`OwnBook` defaults false". The engine's lines are read from the
          golden `expected_option_lines` in `tests/test_uci_surface.cpp`,
          which that test holds verbatim against the binary's `uci` reply, and
          the tune build's from `src/search_params.hpp` through
          `tools/plan_prose_check.py`'s `search_params()`. A search
          parameter's table row and prose default are `--params`'s and are not
          read again here.

What is skipped, by rule and not by list:

  * a word holding `<`, `>`, `*`, `?`, `[`, `]`, `{`, `}`, `$`, `~` or `...`
    is a placeholder or a glob (`<sha>`, `S<nnn>`, `S0nn_*.md`), not a path;
  * a path a tracked `.gitignore` ignores (`.tuning/`, `build/`,
    `books/*.epd`) is the machine's and not the tree's, and so is one under a
    submodule (`tests/doctest/`). The caller's git configuration and global
    excludes file are not read (S420). One limit: `.git/info/exclude` is read
    and cannot be turned off, and a directory pattern there (`books/`)
    shadows the tracked one, so a path under it would read false;
  * a path that does not start at a tracked top-level entry (`~/.venv/...`,
    `/usr/games/stockfish`, a bare `chesso.cpp`) cannot be resolved;
  * a flag on a program that is not in the tree (`cmake`, `git`,
    `fastchess`), and every flag of a doctest test binary, which are the
    framework's (`-tc=`, `--success`);
  * a variable no tracked script reads as `${VAR:-...}` (`CHESSO_ARCH` is a
    CMake cache variable), and a default stated in words, not as a value.

A statement of a recognised form that is not about the tree -- a planted
example, a path narrated as removed -- is named in `NOT_ABOUT_THE_TREE` below
with its reason. An entry there that matches no statement fails the run, so the
list cannot outlive its sentences.

Not checked, and not claimed: what a flag does, a flag in prose or in an
inline command (only fenced ones), a path in a fence other than a program, a
code span wrapped over more than one line break, a default stated about a
CMake or C++ name, a number in prose that is not one of these forms, and every
sentence of `AGENTS.md`, `CLAUDE.md`, `README.md` and the plan files.

A form that recognises no statement in the default documents fails: a check
that matches nothing proves nothing. Each run prints how many statements it
checked of each form.

    python3 -B tools/doc_statement_check.py   # the four documents
    tools/doc_statement_check.py FILE...      # those files, read as manuals
    tools/doc_statement_check.py --list       # every statement and its verdict

Exits 1 on any false statement, stale exception or empty form, and 2 when
REPO is not the top of a git checkout: what is tracked is read from the index,
so an export without `.git` cannot be checked. Standard library only; writes
nothing, `__pycache__` included.
"""

import importlib.util
import os
import re
import shlex
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = ("DEV_MANUAL.md", "MANUAL.md", "TOOLCHAIN.md", "adocs/specs.md")
FORMS = ("FLAG", "PATH", "VAR", "OPTION")

# Sections read by another step: (document, heading text).
SKIPPED_SECTIONS = (("adocs/specs.md", "Open items"),)

# (document, form, the statements' texts, why they are not about the tree).
# A text is the path, `program flag`, `VAR=value` or `Name=value` as the run
# prints it, and stands for each of its occurrences in the document. Every text
# must still match a statement the check finds false, or the run fails.
NOT_ABOUT_THE_TREE = (
    ("DEV_MANUAL.md", "PATH",
     ("src/.DS_Store", "src/.a.cpp.swp", "tests/.test_search.cpp.swp",
      "tools/.DS_Store", "tests/vector", "tests/third_party/nlohmann/vector",
      "tools/json.py", "adocs/data/json.py", "tests/json.pyc",
      "cmake/version.h.in", "cmake/sub/x.cmake"),
     "planted examples: the untracked files the gate's source rules refuse"),
    ("DEV_MANUAL.md", "PATH", ("adocs/data/./x.log", "adocs/data/x.log"),
     "planted examples: a log path spelt two ways, which `Log |` refuses"),
    ("DEV_MANUAL.md", "PATH", ("src/x.cpp",),
     "planted example: the file of tests/test_mutation_check.py's throwaway repository"),
    ("DEV_MANUAL.md", "PATH",
     ("tools/eval_model.hpp", "tools/tuner_model.hpp", ".tuning/anchors.py",
      "adocs/data/S231_sprt_pinned.sh"),
     "narrated as gone: the mirror model deleted at S276, anchors.py moved at "
     "S192, and a script the text says does not exist"),
    ("DEV_MANUAL.md", "FLAG", ("build/tools/datagen --allow-tactical",),
     "narrated: S065's command as run before S082, which the text says datagen "
     "refuses since"),
    ("adocs/specs.md", "PATH", ("adocs/testing.md",),
     "narrated as gone: the ledger the moltke v1 migration deleted (DEC-109)"),
)

PATTERN_CHARS = set("<>*?[]{}$~")
# A wrapper runs the program after it: {name: (its options that take a value,
# the positional arguments before the program)}.
WRAPPERS = {"nohup": ((), 0), "nice": (("-n",), 0), "taskset": (("-c",), 0),
            "env": ((), 0), "setsid": ((), 0), "timeout": (("-s", "-k"), 1),
            "time": ((), 0), "exec": ((), 0)}
INTERPRETERS = re.compile(r"^(?:.*/)?(?:python[0-9.]*|bash|sh)$")
SEPARATORS = {"|", "||", "&&", ";", "&", "(", ")"}
ROOT_VARS = ("root", "repo", "main", "TUNING", "here")


_ENV = []


def git_env():
    """The environment with the caller's repository kept out, as the tests
    keep it out (S418): every variable git lists as naming one is dropped."""
    if not _ENV:
        env = dict(os.environ)
        names = subprocess.run(["git", "rev-parse", "--local-env-vars"],
                               stdout=subprocess.PIPE, universal_newlines=True,
                               check=True).stdout.split()
        for name in names:
            env.pop(name, None)
        # None of the caller's configuration either (S420): what is ignored
        # must not depend on whose machine runs the check.
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        _ENV.append(env)
    return _ENV[0]


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), env=git_env(),
                          stdout=subprocess.PIPE, check=True).stdout


class Tree:
    def __init__(self):
        top = subprocess.run(["git", "-C", REPO, "rev-parse", "--show-toplevel"],
                             env=git_env(), stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, universal_newlines=True)
        if top.returncode or os.path.realpath(top.stdout.strip()) != os.path.realpath(REPO):
            sys.stdout.write("doc_statement_check: needs a git checkout of the repository at %s, "
                             "whose index says what is tracked; an export has none\n" % REPO)
            sys.exit(2)
        self.files = set()
        self.links = set()
        for entry in git("ls-files", "-s", "-z").split(b"\0"):
            if not entry:
                continue
            meta, path = entry.decode("utf-8").split("\t", 1)
            if meta.startswith("160000"):
                self.links.add(path)
            else:
                self.files.add(path)
        self.dirs = set()
        for path in self.files | self.links:
            parts = path.split("/")
            for i in range(1, len(parts)):
                self.dirs.add("/".join(parts[:i]))
        self.top = {p.split("/")[0] for p in self.files | self.links}
        self._ignored = {}

    def holds(self, path):
        return (path in self.files or path in self.dirs or path in self.links
                or path in self.targets())

    def targets(self):
        """`<dir>/<name>` for each `add_executable(<name>` in a tracked
        `<dir>/CMakeLists.txt`: a binary named from its build directory."""
        if not hasattr(self, "_targets"):
            self._targets = set()
            for path in self.files:
                if path.endswith("/CMakeLists.txt"):
                    for name in re.findall(r"add_executable\(\s*([\w.-]+)", self.text(path)):
                        self._targets.add(path.rsplit("/", 1)[0] + "/" + name)
        return self._targets

    def under_link(self, path):
        return any(path.startswith(link + "/") for link in self.links)

    def ignored(self, paths):
        todo = [p for p in paths if p not in self._ignored]
        if todo:
            # The excludes file is turned off because check-ignore -v prints
            # only the winning pattern, and a caller's directory pattern
            # (`books/`) would shadow the tracked one (`books/*.epd`).
            # check-ignore exits 1 when it matches nothing.
            out = subprocess.run(
                ["git", "-C", REPO, "-c", "core.excludesFile=" + os.devnull,
                 "check-ignore", "-v", "--no-index", "--stdin", "-z"],
                input="\0".join(todo).encode("utf-8"), stdout=subprocess.PIPE,
                env=git_env())
            if out.returncode not in (0, 1):
                raise SystemExit("git check-ignore failed: exit %d" % out.returncode)
            hit = tracked_ignores(out.stdout.decode("utf-8"), self.files)
            for p in todo:
                self._ignored[p] = p in hit
        return {p for p in paths if self._ignored[p]}

    def text(self, path):
        try:
            with open(os.path.join(REPO, path), encoding="utf-8", errors="replace") as fh:
                return fh.read()
        except OSError:
            return ""


def tracked_ignores(verbose, files):
    """The paths of `check-ignore -v -z` records whose pattern comes from a
    tracked `.gitignore`: not the caller's excludes file or
    `.git/info/exclude`, and not a `!` pattern, which -v prints too and which
    un-ignores."""
    fields = verbose.split("\0")
    hit = set()
    for i in range(0, len(fields) - 3, 4):
        source, _, pattern, path = fields[i:i + 4]
        if (source in files and os.path.basename(source) == ".gitignore"
                and not pattern.startswith("!")):
            hit.add(path)
    return hit


def blank_fences(lines):
    """(prose lines with fences blanked, [(first line no, fenced lines)])."""
    prose, fences, inside, block, start = [], [], False, [], 0
    for no, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            if inside:
                fences.append((start, block))
            inside, block, start = not inside, [], no + 1
            prose.append("")
        elif inside:
            block.append(line)
            prose.append("")
        else:
            prose.append(line)
    return prose, fences


def skip_sections(name, lines):
    """Blank each section another step owns, heading to the next of its level.
    A `#` line inside a fence is a shell comment, not a heading."""
    prose, _ = blank_fences(lines)
    out, level = [], 0
    for line, outside in zip(lines, prose):
        m = re.match(r"^(#+)\s+(.*?)\s*$", outside)
        if m:
            if level and len(m.group(1)) <= level:
                level = 0
            if (name, m.group(2)) in SKIPPED_SECTIONS:
                level = len(m.group(1))
        out.append("" if level else line)
    return out


def sections(lines):
    """For each line number, the number of its section's heading line."""
    owner, current = {}, 1
    for no, line in enumerate(lines, 1):
        if re.match(r"^#+\s", line):
            current = no
        owner[no] = current
    return owner


def paragraphs(lines):
    """(first line no, text) per blank-line-separated block."""
    out, block, start = [], [], 0
    for no, line in enumerate(lines + [""], 1):
        if line.strip():
            if not block:
                start = no
            block.append(line)
        elif block:
            out.append((start, "\n".join(block)))
            block = []
    return out


def is_pattern(word):
    return "..." in word or any(c in PATTERN_CHARS for c in word)


def clean_path(word):
    word = word.strip("()\"'").rstrip(".,;:")
    while word.startswith("./") or word.startswith("../"):
        word = word[word.index("/") + 1:]
    word = re.sub(r":\d+(?:-\d+)?$", "", word)
    return word.rstrip("/") if len(word) > 1 else word


# --- PATH -------------------------------------------------------------------

SPAN = re.compile(r"`([^`\n]+(?:\n[^`\n]+)?)`")


def path_candidates(tree, word):
    if "/" not in word or is_pattern(word):
        return None
    path = clean_path(word)
    if not path or path.startswith("/") or path.split("/")[0] not in tree.top:
        return None
    if not re.match(r"^[\w.+@-]+(?:/[\w.+@-]+)*$", path):
        return None
    return path


def check_paths(tree, doc, prose):
    found = []
    for start, text in paragraphs(prose):
        for m in SPAN.finditer(text):
            line = start + text.count("\n", 0, m.start())
            for word in m.group(1).split():
                path = path_candidates(tree, word)
                if path is not None:
                    found.append((line, path))
    unknown = [p for _, p in found if not tree.holds(p) and not tree.under_link(p)]
    ignored = tree.ignored(sorted(set(unknown)))
    out = []
    for line, path in found:
        if tree.under_link(path) or path in ignored:
            continue
        out.append(("PATH", doc, line, path, tree.holds(path),
                    "" if tree.holds(path) else "no tracked file or directory"))
    return out


# --- FLAG -------------------------------------------------------------------

FLAG = re.compile(r"^(--?[A-Za-z][\w-]*)(?:=.*)?$")


def commands(block, first):
    """(line no, tokens) per logical command line of a fence."""
    out, held, held_no = [], "", 0
    for i, line in enumerate(block):
        if not held:
            held_no = first + i
        if line.rstrip().endswith("\\"):
            held += line.rstrip()[:-1] + " "
            continue
        text = held + line
        held = ""
        try:
            tokens = shlex.split(text, comments=True)
        except ValueError:
            tokens = text.split("#")[0].split()
        out.append((held_no, tokens))
    return out


def segments(tokens):
    seg = []
    for tok in tokens:
        if tok in SEPARATORS:
            if seg:
                yield seg
            seg = []
        elif tok.endswith(";") and len(tok) > 1:
            seg.append(tok[:-1])
            yield seg
            seg = []
        else:
            seg.append(tok)
    if seg:
        yield seg


def program_of(seg):
    """(program word, its arguments), wrappers, interpreters and VAR= skipped."""
    i = 0
    while i < len(seg):
        tok = seg[i]
        if re.match(r"^[A-Za-z_]\w*=", tok):
            i += 1
        elif tok in WRAPPERS:
            valued, positional = WRAPPERS[tok]
            i += 1
            while i < len(seg) and seg[i].startswith("-"):
                i += 2 if seg[i] in valued else 1
            i += positional
        elif INTERPRETERS.match(tok):
            i += 1
            while i < len(seg) and seg[i].startswith("-"):
                if seg[i] == "-c":
                    return None, []
                i += 1
        else:
            return tok, seg[i + 1:]
    return None, []


def sources_of(tree, prog):
    """Tracked source files of a program word, [] when it is not a repository
    tool, None when it should be one and is not."""
    if is_pattern(prog) or ":" in prog or "/" not in prog and prog not in tree.files:
        return []
    path = clean_path(prog)
    m = re.match(r"^(?:build[\w.-]*/)?(\w+)/([\w.-]+)$", path)
    if m and path not in tree.files and (path.startswith("build") or path in tree.targets()):
        own = "%s/%s.cpp" % (m.group(1), m.group(2))
        if own in tree.files:
            return [own]
        if "%s/%s" % (m.group(1), m.group(2)) in tree.targets():
            return sorted(f for f in tree.files if f.startswith(m.group(1) + "/")
                          and f.endswith((".cpp", ".hpp")))
        return None
    if path in tree.files:
        return [path]
    if path.split("/")[0] in tree.top and not tree.ignored([path]):
        return None
    return []


def parses(flag, text, shell):
    """The flag as a string literal, `"--out"` or `'--out='`, or in a shell
    script as a case pattern, `--fast)` or `--fast|-f)`. A comment or a usage
    line naming it is not a parser taking it: `tools/datagen.cpp` names
    `--allow-tactical` in comments only, and refuses it."""
    f = re.escape(flag)
    if re.search(r"[\"']" + f + r"[\"'=]", text):
        return True
    return shell and re.search(r"(?:^|[\s|(])" + f + r"[)|]", text, re.M) is not None


def is_doctest(srcs, text):
    """A C++ test built on doctest: its command line is the framework's."""
    return all(s.endswith(".cpp") for s in srcs) and re.search(
        r'^\s*#\s*include\s*[<"][^>"]*doctest\.h[>"]', text, re.M) is not None


def check_flags(tree, doc, fences):
    out = []
    for first, block in fences:
        for line, tokens in commands(block, first):
            for seg in segments(tokens):
                prog, args = program_of(seg)
                if not prog:
                    continue
                srcs = sources_of(tree, prog)
                if srcs is None:
                    out.append(("FLAG", doc, line, clean_path(prog), False,
                                "the program is no tracked file"))
                    continue
                if not srcs:
                    continue
                text = "\n".join(tree.text(s) for s in srcs)
                if is_doctest(srcs, text):
                    continue
                shell = any(s.endswith(".sh") for s in srcs)
                for arg in args:
                    arg = arg.strip("[]")
                    m = FLAG.match(arg)
                    if not m:
                        continue
                    flag = m.group(1)
                    ok = parses(flag, text, shell)
                    out.append(("FLAG", doc, line, "%s %s" % (clean_path(prog), flag),
                                ok, "" if ok else "not in " + ", ".join(srcs[:3])))
    return out


# --- VAR --------------------------------------------------------------------

VAR_STATED = re.compile(
    r"`([A-Z][A-Z0-9_]*)`(?:'s)?\s*(?:\(|,)?\s*"
    r"(?:defaults\s+to|by\s+default|default)\s+"
    r"(?:`([^`]+)`|\*\*([^*]+)\*\*|([^\s`]+))")

# "`RELAY_PYTHON` names the python, `~/.venv/chess/bin/python` by default":
# the value in a code span followed by "by default", no other span between.
# "under `.tuning/` by default" (or "in", "below") names where the default
# lies, not the default, and is not read.
VAR_BY_DEFAULT = re.compile(
    r"`([A-Z][A-Z0-9_]*)`(?![^`.;]{0,40}?\b(?:under|in|below)\s+`[^`]+`\s+by\s+default)"
    r"[^`.;]{1,40}?`([^`]+)`\s+by\s+default")


def script_defaults(tree):
    """{script: {VAR: [default, ...]}} over tracked shell scripts."""
    out = {}
    for path in tree.files:
        if not path.endswith(".sh"):
            continue
        text = tree.text(path)
        found = {}
        for m in re.finditer(r"\$\{([A-Z][A-Z0-9_]*):-((?:[^{}]|\{[^{}]*\})*)\}", text):
            found.setdefault(m.group(1), []).append(m.group(2))
        if found:
            out[path] = found
    return out


def through_name(tree, script, default):
    """A default that is one bare `$name` read through that name's one
    assignment in the script."""
    m = re.match(r"^\$\{?(\w+)\}?$", default)
    if not m or m.group(1) in ROOT_VARS:
        return default
    rhs = re.findall(r"^\s*(?:local\s+)?" + m.group(1) + r"=(.*)$",
                     tree.text(script), re.M)
    if len(rhs) != 1:
        return default
    return rhs[0].strip().strip("\"'")


def value_words(value):
    """The literal words of a value, each variable or placeholder one `*`."""
    value = re.sub(r"^~/", "$HOME/", value)
    value = re.sub(r"^\$\{?(?:%s)\}?/" % "|".join(ROOT_VARS), "", value)
    value = re.sub(r"\$\{[^}]*\}|\$\w+|<[^>]*>", "*", value)
    value = value.strip().rstrip("/")
    return re.split(r"[/]", value)


def default_matches(stated, default):
    stated = stated.strip("`").strip()
    if default.startswith("$("):
        cmd = default[2:].split()
        return bool(cmd) and stated.split()[0] == cmd[0]
    return value_words(stated) == value_words(default)


def scripts_named(tree, text):
    named = []
    for m in re.finditer(r"[\w./-]+\.sh\b", text):
        path = clean_path(m.group(0))
        if path in tree.files:
            named.append((m.start(), path))
    return named


def check_vars(tree, doc, lines, prose, defaults):
    owner = sections(prose)
    out = []
    for start, text in paragraphs(prose):
        stated_at = [(m, m.group(2) or m.group(3) or m.group(4).rstrip(".,;:)"))
                     for m in VAR_STATED.finditer(text)]
        stated_at += [(m, m.group(2)) for m in VAR_BY_DEFAULT.finditer(text)]
        for m, stated in stated_at:
            var = m.group(1)
            holders = {s: d[var] for s, d in defaults.items() if var in d}
            if not holders:
                continue
            line = start + text.count("\n", 0, m.start())
            before = "\n".join(lines[owner[line] - 1:line - 1]) + "\n" + \
                text[:m.start()].split("\n")[-1]
            script = None
            for _, path in reversed(scripts_named(tree, before)):
                if path in holders:
                    script = path
                    break
            if script is None and len(holders) == 1:
                script = next(iter(holders))
            label = "%s=%s" % (var, stated)
            if script is None:
                out.append(("VAR", doc, line, label, False,
                            "no script named before it in its section has ${%s:-...}" % var))
                continue
            values = [through_name(tree, script, d) for d in holders[script]]
            ok = any(default_matches(stated, v) for v in values)
            out.append(("VAR", doc, line, label, ok,
                        "" if ok else "%s has ${%s:-%s}" % (script, var, holders[script][0])))
    return out


# --- OPTION -----------------------------------------------------------------

OPTION_LINE = re.compile(
    r"option name (.+?) type (\w+) default (\S*)(?: min (-?\d+) max (-?\d+))?")
OPTION_ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*(\w+)\s*\|\s*`?([^|`]*?)`?\s*\|")


def engine_options(tree):
    """{name: default} from the golden and the tune build's parameters."""
    text = tree.text("tests/test_uci_surface.cpp")
    m = re.search(r"expected_option_lines\s*=\s*\{(.*?)\};", text, re.S)
    release = {}
    for line in re.findall(r'"([^"]*)"', m.group(1) if m else ""):
        o = OPTION_LINE.match(line)
        if o:
            release[o.group(1)] = o.group(3)
    spec = importlib.util.spec_from_file_location(
        "plan_prose_check", os.path.join(REPO, "tools", "plan_prose_check.py"))
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True  # "writes nothing", even run without -B
    spec.loader.exec_module(module)
    tune = {name: str(v[0]) for name, v in module.search_params().items()}
    # An empty table would make every option statement vacuous: fail instead.
    if not release or not tune:
        raise SystemExit("doc_statement_check: no option lines read from "
                         "tests/test_uci_surface.cpp or src/search_params.hpp")
    return release, tune


def check_options(doc, lines, prose, release, tune):
    out = []
    every = dict(tune)
    every.update(release)
    for no, line in enumerate(lines, 1):
        for m in OPTION_LINE.finditer(line):
            name, stated = m.group(1), m.group(3)
            if name in every:
                ok = stated == every[name]
                out.append(("OPTION", doc, no, "%s=%s" % (name, stated), ok,
                            "" if ok else "the engine says default " + every[name]))
        m = OPTION_ROW.match(line)
        if m and m.group(1) in release:
            name, stated = m.group(1), m.group(3).strip()
            ok = stated == release[name]
            out.append(("OPTION", doc, no, "%s=%s" % (name, stated), ok,
                        "" if ok else "the engine says default " + release[name]))
    names = "|".join(re.escape(n) for n in sorted(release, key=len, reverse=True))
    if not names:
        return out
    prose_form = re.compile(
        r"`(%s)`[^.`\n]{0,25}?\bdefaults?\b(?:\s+(?:to|is))?\s+`?([\w<>.+-]+)`?" % names)
    for start, text in paragraphs(prose):
        # A newline and a space are the same length, so offsets carry over.
        for m in prose_form.finditer(text.replace("\n", " ")):
            line = start + text.count("\n", 0, m.start())
            name, stated = m.group(1), m.group(2).rstrip(".,;")
            ok = stated == release[name]
            out.append(("OPTION", doc, line, "%s=%s" % (name, stated), ok,
                        "" if ok else "the engine says default " + release[name]))
    return out


# --- run --------------------------------------------------------------------

def check(paths):
    tree = Tree()
    defaults = script_defaults(tree)
    release, tune = engine_options(tree)
    results = []
    for path in paths:
        rel = os.path.relpath(os.path.abspath(path), REPO)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        lines = skip_sections(rel, lines)
        prose, fences = blank_fences(lines)
        results += check_flags(tree, rel, fences)
        results += check_paths(tree, rel, prose)
        results += check_vars(tree, rel, lines, prose, defaults)
        results += check_options(rel, lines, prose, release, tune)
    return results


def main(argv):
    listing = "--list" in argv
    argv = [a for a in argv if a != "--list"]
    default_set = not argv
    paths = [os.path.join(REPO, d) for d in DOCS] if default_set else argv
    results = check(paths)
    used = set()
    failures = 0
    for form, doc, line, text, ok, why in results:
        if listing:
            print("%s:%d: %s %s %s" % (doc, line, "true " if ok else "FALSE", form, text))
        if ok:
            continue
        if any(e[:2] == (doc, form) and text in e[2] for e in NOT_ABOUT_THE_TREE):
            used.add((doc, form, text))
            continue
        failures += 1
        print("%s:%d: FALSE %s %s -- %s. Correct the statement, or, if it is not about "
              "the tree, name it in NOT_ABOUT_THE_TREE in tools/doc_statement_check.py"
              % (doc, line, form, text, why))
    if default_set:
        for doc, form, texts, _ in NOT_ABOUT_THE_TREE:
            for text in texts:
                if (doc, form, text) not in used:
                    failures += 1
                    print("%s: STALE exception %s %s -- no false statement matches it any "
                          "more: remove it from NOT_ABOUT_THE_TREE in "
                          "tools/doc_statement_check.py" % (doc, form, text))
    counts = {f: sum(1 for r in results if r[0] == f) for f in FORMS}
    for form in FORMS:
        if default_set and counts[form] == 0:
            failures += 1
            print("EMPTY %s: no statement of this form is left in the documents. State "
                  "one in a form the docstring of tools/doc_statement_check.py lists, "
                  "or drop the form from FORMS there with the reason" % form)
    print("checked: " + ", ".join("%s %d" % (f, counts[f]) for f in FORMS) +
          "; excepted %d; false %d" % (len(used), failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
