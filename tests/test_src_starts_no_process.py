#!/usr/bin/env python3
"""The engine starts no process: the premise of the gate's probe. S405.

WHY. tools/gate.sh runs every binary it probes in a process group of its own
and kills that group at the deadline or on the way out (S400). A child that
leaves the group with setsid, or outlives a binary that ended normally, is out
of that reach, and S405 recorded it rather than handled it, because chesso
starts no process: the gate owes it nothing there. This test holds that
premise, so it is checked and not remembered: a call that starts a process,
added under src/, turns it red, and the decision is to be revisited then.

WHAT IS READ. The C and C++ sources git tracks under src/ (`git ls-files`),
their working files, as the build compiles them; an untracked file is the
gate's to refuse (S400), not this test's to read. Comments and string and
character literals are blanked first, line breaks kept, so a chess "fork" in
a comment or a command in a string is not a call. A call is one of NAMES,
whole, followed by `(` across any blank, and not a member: `std::system(`
and `::fork (` are calls, `my_fork(`, `system_clock::now()`, `obj.system(`
and `p->fork(` are not. `std::thread` starts a thread, not a process, and is
not refused.

WHAT IS NOT SEEN, by construction: a call through a macro or a function
pointer, a name in parentheses (`(fork)()`), a backslash-newline between the
name and its `(`, and `syscall`; the calls that start a process under names
outside NAMES -- `forkpty`, macOS's `execvP`, `pidfd_spawn`, `pidfd_spawnp`,
`wordexp` (a shell for `$(...)`) and Windows' `_popen`; a source whose suffix
is outside SUFFIXES, such as `.inc`; and an assembler `call fork` in
src/openings_embedded.S, which holds the opening book's bytes and nothing that
runs. Each of these was planted in a tracked copy of src/ and passed (S405's
fast check, its F5).

The tree is asserted only after the same reading has been shown to find each
name planted in a sandbox copy of src/, and to pass each non-call form, so a
reading that finds nothing has been seen able to find something.

    test_src_starts_no_process.py [<source root>]
"""

import functools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
for _name in subprocess.run(["git", "rev-parse", "--local-env-vars"], check=True,
                            stdout=subprocess.PIPE, text=True).stdout.split():
    os.environ.pop(_name, None)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    ROOT = os.path.abspath(sys.argv.pop(1))

# fork and vfork; the exec family, fexecve and execveat among it; posix_spawn
# and its helpers; popen; system; setsid, which is how a child leaves the
# group; daemon; clone and clone3, Linux's own.
NAMES = ("fork", "vfork", "execl", "execlp", "execle", "execv", "execvp", "execvpe",
         "execve", "fexecve", "execveat", "posix_spawn", "posix_spawnp", "popen",
         "system", "setsid", "daemon", "clone", "clone3")
SUFFIXES = (".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx", ".inl", ".ipp", ".S")

# Not after a word character, so `my_fork` is not `fork`; not after `.` or
# `->`, so a member function of that name is not the C library's.
CALL = re.compile(r"(?<![\w.])(?<!->)(" + "|".join(NAMES) + r")\s*\(")

GIT_ENV = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ALLOW_PROTOCOL="file")


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), env=GIT_ENV, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def tracked_sources(root):
    """The C and C++ files git tracks under src/, as paths from `root`."""
    listed = git(root, "ls-files", "-z", "--", "src/").decode().split("\0")
    return sorted(path for path in listed if path.endswith(SUFFIXES))


# Comments, raw strings, strings and character literals, leftmost first, so a
# `//` inside a string is the string's and a quote inside a comment the
# comment's. A quote after a word character is a digit separator (1'000) and
# not a character literal; a raw string's body holds quotes unescaped.
LITERAL = re.compile(r"//[^\n]*"
                     r"|/\*.*?(?:\*/|\Z)"
                     r"|(?<!\w)(?:u8|u|U|L)?R\"(?P<delim>[^(\s\"\\]*)\(.*?\)(?P=delim)\""
                     r"|\"(?:\\.|[^\"\\\n])*\""
                     r"|(?<!\w)'(?:\\.|[^'\\\n])*'", re.S)


def blank_comments_and_literals(text):
    """`text` with every comment and every string or character literal turned
    into spaces, line breaks kept, so offsets keep their line numbers."""
    return LITERAL.sub(lambda match: re.sub(r"[^\n]", " ", match.group(0)), text)


# Remembered by text, so the sandbox's unchanged copies are read once across
# its many plantings; the tree's own reading is the same function.
@functools.lru_cache(maxsize=None)
def calls_in(text):
    """[(line, name)] for every call in `text` that starts a process."""
    code = blank_comments_and_literals(text)
    return tuple((code.count("\n", 0, match.start()) + 1, match.group(1))
                 for match in CALL.finditer(code))


def process_calls(root):
    """[(path, line, name)] over the tracked sources under `root`'s src/."""
    found = []
    for path in tracked_sources(root):
        with open(os.path.join(root, path), encoding="utf-8", errors="replace") as handle:
            found += [(path, line, name) for line, name in calls_in(handle.read())]
    return found


class Sandbox:
    """A git repository in a temporary directory holding a copy of the C and
    C++ sources this tree tracks under src/, each added to its index."""

    def __enter__(self):
        self.root = tempfile.mkdtemp(prefix="chesso-src-process.")
        git(self.root, "init", "-q")
        for path in tracked_sources(ROOT):
            os.makedirs(os.path.dirname(os.path.join(self.root, path)), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, path), os.path.join(self.root, path))
        git(self.root, "add", "--", "src")
        return self

    def plant(self, name, text, tracked=True):
        path = os.path.join(self.root, "src", name)
        with open(path, "w") as handle:
            handle.write(text)
        if tracked:
            git(self.root, "add", "--", os.path.join("src", name))
        return os.path.join("src", name)

    def remove(self, relative):
        git(self.root, "rm", "-q", "--cached", "--ignore-unmatch", "--", relative)
        os.remove(os.path.join(self.root, relative))

    def __exit__(self, *exc):
        shutil.rmtree(self.root)


class SrcStartsNoProcess(unittest.TestCase):

    def test_1_each_name_planted_is_found(self):
        # Written out again and not read from NAMES, so a name dropped from
        # the reading is a planted name not found.
        required = ("fork", "vfork", "execl", "execlp", "execle", "execv", "execvp", "execvpe",
                    "execve", "fexecve", "execveat", "posix_spawn", "posix_spawnp", "popen",
                    "system", "setsid", "daemon", "clone", "clone3")
        with Sandbox() as box:
            self.assertEqual(process_calls(box.root), [],
                             "the sandbox copy of src/ is not clean before planting")
            for index, name in enumerate(required):
                # A C source and header too, so a reading that keeps only the
                # C++ suffixes is a planted name not found (S405's fast check,
                # its K24 survived the two C++ suffixes alone; S408).
                for suffix in (".cpp", ".hpp", ".c", ".h"):
                    path = box.plant("planted_%d%s" % (index, suffix),
                                     "#include <unistd.h>\n\nint s405_planted()\n{\n"
                                     "  return %s(0);\n}\n" % name)
                    self.assertEqual(process_calls(box.root), [(path, 5, name)],
                                     "%s( planted in %s was not found at its line" % (name, path))
                    box.remove(path)

    def test_2_call_forms_are_found(self):
        forms = ("  std::system(\"true\");\n", "  (void)::fork ();\n",
                 "  pid_t p = vfork\n    ();\n", "  if (!popen(\"x\", \"r\")) {}\n",
                 "  return setsid();\n", "  x = 1; daemon(0, 0);\n",
                 "  int n = 1'000; (void)fork(); n = 2'000;\n")
        with Sandbox() as box:
            for index, form in enumerate(forms):
                path = box.plant("form_%d.cpp" % index, "void s405_form()\n{\n" + form + "}\n")
                found = process_calls(box.root)
                self.assertEqual(len(found), 1, "the call [%s] was not found once: %s"
                                 % (form.strip(), found))
                self.assertEqual(found[0][:2], (path, 3), form.strip())
                box.remove(path)

    def test_3_names_that_are_not_calls_pass(self):
        rows = ("  my_fork(1);\n", "  forked(2);\n", "  fork_count(3);\n",
                "  auto t = std::chrono::system_clock::now();\n", "  obj.system(1);\n",
                "  p->fork();\n", "  const char *s = \"fork() and system(\\\"x\\\")\";\n",
                "  char c = '('; // a fork (two attacks), system( in a comment\n",
                "  /* popen(\"x\") and\n     execv(a, b) in a block comment */\n",
                "  const char *r = R\"x(posix_spawn(\"y\"))x\";\n",
                "  const char *r = R\"(a\"b) system(\"c)\";\n",
                "  char q = '\"'; const char *s = \" system(1) \";\n", "  int daemon_mode = 1;\n",
                "  std::thread job([] { work(); });\n", "  int n = 1'000; clone_board(n);\n")
        with Sandbox() as box:
            for index, row in enumerate(rows):
                path = box.plant("row_%d.cpp" % index, "void s405_row()\n{\n" + row + "}\n")
                self.assertEqual(process_calls(box.root), [],
                                 "[%s] was read as a call that starts a process" % row.strip())
                box.remove(path)

    def test_4_an_untracked_file_is_not_read(self):
        with Sandbox() as box:
            path = box.plant("untracked.cpp", "int f()\n{\n  return fork();\n}\n", tracked=False)
            self.assertEqual(process_calls(box.root), [],
                             "an untracked %s was read; the reading is the tracked sources'" % path)
            git(box.root, "add", "--", path)
            self.assertEqual(process_calls(box.root), [(path, 3, "fork")],
                             "the same file, added, was not read")

    def test_5_the_tree_starts_no_process(self):
        sources = tracked_sources(ROOT)
        self.assertGreaterEqual(len(sources), 10,
                                "fewer than 10 tracked sources under %s/src: %s" % (ROOT, sources))
        self.assertIn("src/chesso.cpp", sources)
        found = process_calls(ROOT)
        self.assertEqual(found, [], "src/ starts a process, which S405's decision rests on its "
                         "not doing (DEV_MANUAL.md, \"What the deadline cannot reach\"): %s"
                         % ", ".join("%s:%d %s(" % row for row in found))


if __name__ == "__main__":
    unittest.main(verbosity=1)
