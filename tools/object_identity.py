#!/usr/bin/env python3
"""Whether two trees compile src/ to the same object code: the proof a
comment-only commit owes (S423).

    tools/object_identity.py --scratch DIR [--repo DIR] [--jobs N] A B
    tools/object_identity.py --scratch DIR [--repo DIR] [--jobs N] A --worktree

A and B are commits; `--worktree` takes the working tree as it is in place of
B: every file `git ls-files --cached --others --exclude-standard` lists, so
staged, unstaged and untracked-not-ignored edits all count. Exits 0 and prints
OBJECT-IDENTITY: identical when both checks below pass, 1 and
OBJECT-IDENTITY: different naming what differs when one fails, 2 when it
cannot answer (a refusal or a failed build).

WHAT IS COMPARED.

1. Object code. Each side is written out at the same absolute path, DIR/tree,
   the second after the first is removed: a commit by `git archive`, the
   working tree by copying the files above. So every path a unit compiles in
   -- `__FILE__`, the book's `.incbin`, a diagnostic -- is the same text on
   both sides. Each side is configured twice in DIR/tree/build, as the Release
   build and as the tune build (`-DCHESSO_TUNE=ON`), and the targets
   src/CMakeLists.txt defines (`add_library`, `add_executable`) are built: for
   the engine, chesso_engine, chesso_engine_trace and chesso. Every `*.o`
   under build/src/ is then compared byte for byte, release with release and
   tune with tune; a unit on one side only is a difference. A differing object
   is named with the ELF sections whose bytes differ.
   No git repository is visible from DIR/tree: git is asked there under
   GIT_CEILING_DIRECTORIES=DIR (the caller's list kept after it) and the run
   refuses if it finds one. So cmake/build_info.cmake stamps `unknown` on both
   sides and chesso.cpp's object carries no commit; the stamp each build wrote
   is printed. The caller's GIT_DIR and the other variables
   `git rev-parse --local-env-vars` lists are cleared for the builds.

2. Tokens. Every file under src/ whose text differs between the sides is read
   as tokens with its comments removed -- identifiers, numbers, literals
   whole, punctuation -- and the two token lists compared. This is what sees
   a code change no object holds: in a header no unit includes, or in an
   inline function or template no unit of src/ uses (tests and tools may).
   A file on one side only is a difference.

WHAT IT CANNOT SEE.
- Builds other than these two: Debug (asserts and LOG_* compiled in), the
  sanitizer build, PGO, another compiler, another -march. In Release and
  tune, NDEBUG removes every `assert` and src/log.hpp's LOG_* macros compile to
  `if (false)`; no file under src/ names `__LINE__`, `__FILE__`, `__func__` or
  `__PRETTY_FUNCTION__` (S423 read it at 2f874677), so a line moved by a
  comment edit moves nothing in these objects. In Debug every `assert` embeds
  its line, so the same edit changes the Debug objects of each unit that
  asserts below the edit; the tool does not build Debug.
- What the tests and tools compile from src/ headers: compared by tokens only
  (2), not as objects.
- A comment's text that something reads as data: a mutant anchor in
  tools/mutants/ holding comment text (tests/test_mutation_check.py's
  MutantAnchorsTest reads those), a citation of a phrase. Comments never reach
  a macro: the preprocessor replaces each by a space before it expands one.
- Files outside src/: CMake, cmake/, flags. They are part of each side's
  tree, so a change there that moves an object is seen as that object; a
  change that moves no src/ object is not reported.

Run it at nice 19: four builds of the engine. `--jobs` (default 4) is make's.
DIR must not exist or be empty; it is left in place for the caller to
inspect and remove, `tree/` holding the second side.
"""
import argparse
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import tarfile

SOURCE_SUFFIXES = (".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx", ".inl", ".ipp", ".S")
TARGET = re.compile(r"^\s*add_(?:library|executable)\s*\(\s*([A-Za-z0-9_]+)", re.M)


class Refused(Exception):
    pass


def clean_env(ceiling):
    env = dict(os.environ)
    names = subprocess.run(["git", "rev-parse", "--local-env-vars"], stdout=subprocess.PIPE,
                           text=True, check=True).stdout.split()
    for name in names:
        env.pop(name, None)
    inherited = env.get("GIT_CEILING_DIRECTORIES")
    env["GIT_CEILING_DIRECTORIES"] = ceiling + (":" + inherited if inherited else "")
    return env


def git(repo, env, *args, data=False):
    r = subprocess.run(["git", "-C", repo] + list(args), env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise Refused("git %s: %s" % (" ".join(args), r.stderr.decode().strip()))
    return r.stdout if data else r.stdout.decode()


def write_commit(repo, env, sha, tree):
    archive = subprocess.Popen(["git", "-C", repo, "archive", "--format=tar", sha], env=env,
                               stdout=subprocess.PIPE)
    with tarfile.open(fileobj=archive.stdout, mode="r|") as tar:
        # "tar" keeps modes and links as git wrote them; the filter argument
        # exists from 3.12 (and in the security releases before it).
        if hasattr(tarfile, "tar_filter"):
            tar.extractall(tree, filter="tar")
        else:
            tar.extractall(tree)
    if archive.wait() != 0:
        raise Refused("git archive %s failed" % sha)


def write_worktree(repo, env, tree):
    listed = git(repo, env, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    for rel in sorted(set(p for p in listed.split("\0") if p)):
        src = os.path.join(repo, rel)
        if not os.path.lexists(src) or os.path.isdir(src):
            continue
        dst = os.path.join(tree, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst, follow_symlinks=False)


def targets_of(tree):
    path = os.path.join(tree, "src", "CMakeLists.txt")
    with open(path) as handle:
        text = re.sub(r"#[^\n]*", "", handle.read())
    names = TARGET.findall(text)
    if not names:
        raise Refused("src/CMakeLists.txt defines no target")
    return names


def build(tree, kind, jobs, env, log):
    builddir = os.path.join(tree, "build")
    configure = ["cmake", "-S", tree, "-B", builddir, "-DCMAKE_BUILD_TYPE=Release",
                 "-DCHESSO_TUNE=%s" % ("ON" if kind == "tune" else "OFF")]
    steps = [configure, ["cmake", "--build", builddir, "-j%d" % jobs, "--target"] + targets_of(tree)]
    for cmd in steps:
        r = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        log.write("$ %s\n%s\n" % (" ".join(cmd), r.stdout))
        if r.returncode != 0:
            raise Refused("%s build failed at `%s`; see %s" % (kind, " ".join(cmd[:2]), log.name))
    stamp = None
    info = os.path.join(builddir, "generated", "chesso_build_info.hpp")
    if os.path.exists(info):
        with open(info) as handle:
            m = re.search(r'COMMIT\s+"([^"]*)"', handle.read())
        stamp = m.group(1) if m else "?"
    found = {}
    top = os.path.join(builddir, "src")
    for root, _dirs, files in os.walk(top):
        for name in files:
            if name.endswith(".o"):
                path = os.path.join(root, name)
                with open(path, "rb") as handle:
                    found[os.path.relpath(path, builddir)] = handle.read()
    if not found:
        raise Refused("%s build left no object under build/src/" % kind)
    return found, stamp


def elf_sections(data):
    """{name: sha256 of contents} of an ELF64 little-endian object, or {}."""
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        return {}
    shoff, = struct.unpack_from("<Q", data, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    headers = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize) for i in range(shnum)]
    strtab = headers[shstrndx]
    names = data[strtab[4]:strtab[4] + strtab[5]]
    out = {}
    for h in headers:
        name = names[h[0]:names.index(b"\0", h[0])].decode()
        body = b"" if h[1] == 8 else data[h[4]:h[4] + h[5]]
        key = name
        k = 2
        while key in out:
            key = "%s#%d" % (name, k)
            k += 1
        out[key] = hashlib.sha256(body + struct.pack("<Q", h[5])).hexdigest()
    return out


TOKEN = re.compile(r"""(?P<raw>(?:u8|u|U|L)?R"(?P<d>[^(\s"\\]{0,16})\(.*?\)(?P=d)")"""
                   r'''|(?:u8|u|U|L)?"(?:\\.|[^"\\\n])*"'''
                   r"""|(?:u8|u|U|L)?'(?:\\.|[^'\\\n])+'"""
                   r"|//[^\n]*|/\*.*?\*/"
                   r"|\.?\d(?:[\w.']|[eEpP][+-])*"
                   r"|[A-Za-z_]\w*"
                   r"|\S", re.S)


def tokens(text):
    """Tokens of C, C++ or preprocessed assembly with comments dropped. A
    backslash-newline joins lines first, as translation phase 2 does."""
    text = text.replace("\\\n", "")
    return [m.group(0) for m in TOKEN.finditer(text)
            if not m.group(0).startswith(("//", "/*"))]


def src_files(tree):
    out = {}
    top = os.path.join(tree, "src")
    for root, _dirs, files in os.walk(top):
        for name in files:
            if name.endswith(SOURCE_SUFFIXES):
                path = os.path.join(root, name)
                with open(path, "rb") as handle:
                    out[os.path.relpath(path, tree)] = handle.read()
    return out


def materialise(side, repo, env, tree):
    if os.path.lexists(tree):
        shutil.rmtree(tree)
    os.makedirs(tree)
    if side == "worktree":
        write_worktree(repo, env, tree)
    else:
        write_commit(repo, env, side, tree)
    probe = subprocess.run(["git", "-C", tree, "rev-parse", "--git-dir"], env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if probe.returncode == 0:
        raise Refused("git finds a repository from %s (%s): the stamp would name a commit"
                      % (tree, probe.stdout.strip()))


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--scratch", required=True)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--worktree", action="store_true")
    parser.add_argument("revs", nargs="+")
    args = parser.parse_args(argv)
    if len(args.revs) != (1 if args.worktree else 2):
        parser.error("give two commits, or one commit and --worktree")
    try:
        scratch = os.path.realpath(args.scratch)
        if os.path.exists(scratch) and os.listdir(scratch):
            raise Refused("%s exists and is not empty" % scratch)
        os.makedirs(scratch, exist_ok=True)
        env = clean_env(scratch)
        repo = git(os.path.abspath(args.repo), env, "rev-parse", "--show-toplevel").strip()
        sides = [git(repo, env, "rev-parse", "--verify", r + "^{commit}").strip() for r in args.revs]
        if args.worktree:
            sides.append("worktree")
        tree = os.path.join(scratch, "tree")
        compiler = subprocess.run(["c++", "--version"], stdout=subprocess.PIPE, text=True).stdout
        print("repository %s" % repo)
        print("A %s" % sides[0])
        print("B %s" % sides[1])
        print("built at %s, %s" % (tree, compiler.split("\n")[0]))
        objects, texts = {}, {}
        with open(os.path.join(scratch, "build.log"), "w") as log:
            for label, side in zip("AB", sides):
                materialise(side, repo, env, tree)
                texts[label] = src_files(tree)
                for kind in ("release", "tune"):
                    found, stamp = build(tree, kind, args.jobs, env, log)
                    objects[(label, kind)] = found
                    print("%s %-7s %3d objects%s" % (label, kind, len(found),
                                                    "" if stamp is None else ", stamp %s" % stamp))
        differ = []
        for kind in ("release", "tune"):
            a, b = objects[("A", kind)], objects[("B", kind)]
            same = 0
            for path in sorted(set(a) | set(b)):
                if path not in a or path not in b:
                    differ.append("%s object %s on %s only" % (kind, path, "B" if path not in a else "A"))
                elif a[path] != b[path]:
                    sa, sb = elf_sections(a[path]), elf_sections(b[path])
                    parts = sorted(n for n in set(sa) | set(sb) if sa.get(n) != sb.get(n))
                    differ.append("%s object %s differs: sections %s" % (kind, path, " ".join(parts) or "?"))
                else:
                    same += 1
            print("%-7s objects byte-identical: %d of %d" % (kind, same, len(set(a) | set(b))))
        changed = 0
        for path in sorted(set(texts["A"]) | set(texts["B"])):
            ta, tb = texts["A"].get(path), texts["B"].get(path)
            if ta == tb:
                continue
            changed += 1
            if ta is None or tb is None:
                differ.append("file %s on %s only" % (path, "B" if ta is None else "A"))
            elif tokens(ta.decode("utf-8", "replace")) != tokens(tb.decode("utf-8", "replace")):
                differ.append("tokens of %s differ" % path)
        print("src/ files whose text differs: %d" % changed)
        for line in differ:
            print("  " + line)
        print("OBJECT-IDENTITY: %s" % ("different" if differ else "identical"))
        return 1 if differ else 0
    except Refused as why:
        print("OBJECT-IDENTITY: refused: %s" % why)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
