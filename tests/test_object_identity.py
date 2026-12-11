#!/usr/bin/env python3
"""tools/object_identity.py sees a code change and passes a comment change. S423.

WHY. The refactor of DEC-408 proves each comment-only commit by object code:
the release and the tune objects of every src/ unit byte-identical before and
after. A tool that answered "identical" to everything would pass every such
commit, so the answer is first seen to be "different" on a change that is
code, in a fixture small enough that no case compiles the engine.

THE FIXTURE. A git repository in a temporary directory with a root
CMakeLists.txt and a src/ of four files: a.cpp (a release branch and a tune
branch under `#ifdef CHESSO_TUNE`, and `__FILE__`), h.hpp (included by
a.cpp), lonely.hpp (included by nothing) and l.cpp (`__LINE__`). Each case
commits one edit on top of the first commit and runs the tool on the pair, or
on the first commit and the working tree.

    a comment reworded in a.cpp                   identical, exit 0
    one token of a.cpp's release branch           release object differs, exit 1
    one token of a.cpp's tune branch              tune object differs, release identical, exit 1
    one token of lonely.hpp, in the working tree  objects identical, its tokens differ, exit 1
    a comment line added above l.cpp's __LINE__   the objects differ, exit 1
    a unit b.cpp added                            its objects on B only, exit 1

The first case passes only because both sides are built at one path:
`__FILE__` is in a.cpp's object. The last asserts the object lines and not
only the token check's, which names the new file too. The tool runs under
the fixture's git environment, as every git call here does: it honours its
caller's configuration (DEC-421), and a global `core.attributesFile` would
otherwise reach the archive it builds from. Six runs of four configures and
builds of the fixture: 5.7 s at S423 by unittest's own count, run outside
ctest at nice 10. Stdlib, git, cmake and c++.
"""
import os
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
TOOL = os.path.join(ROOT, "tools", "object_identity.py")

GIT_ENV = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="fixture", GIT_AUTHOR_EMAIL="fixture@invalid",
               GIT_COMMITTER_NAME="fixture", GIT_COMMITTER_EMAIL="fixture@invalid")

FILES = {
    "CMakeLists.txt": "cmake_minimum_required(VERSION 3.18)\n"
                      "project(Fixture CXX)\n"
                      "option(CHESSO_TUNE \"fixture\" OFF)\n"
                      "add_subdirectory(src)\n",
    "src/CMakeLists.txt": "file(GLOB SRCS RELATIVE ${CMAKE_CURRENT_SOURCE_DIR} *.cpp)\n"
                          "add_library(fixture STATIC ${SRCS})\n"
                          "if(CHESSO_TUNE)\n"
                          "  target_compile_definitions(fixture PUBLIC CHESSO_TUNE)\n"
                          "endif()\n",
    "src/h.hpp": "#pragma once\n\ninline int twice(int x) { return 2 * x; }\n",
    "src/lonely.hpp": "#pragma once\n\ninline int nobody() { return 7; }\n",
    "src/a.cpp": "#include \"h.hpp\"\n\n"
                 "const char* fixture_file() { return __FILE__; }\n\n"
                 "int fixture_value()\n{\n"
                 "  // the value a case edits\n"
                 "#ifdef CHESSO_TUNE\n"
                 "  return twice(2);\n"
                 "#else\n"
                 "  return twice(3);\n"
                 "#endif\n}\n",
    "src/l.cpp": "int fixture_line()\n{\n  return __LINE__;\n}\n",
}


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), env=GIT_ENV, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout


class Fixture:
    def __enter__(self):
        self.top = tempfile.mkdtemp(prefix="chesso-object-identity.")
        self.repo = os.path.join(self.top, "repo")
        os.makedirs(os.path.join(self.repo, "src"))
        for rel, text in FILES.items():
            self.write(rel, text)
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "base")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        self.runs = 0
        return self

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as handle:
            handle.write(text)

    def edit(self, rel, old, new, commit=True):
        path = os.path.join(self.repo, rel)
        with open(path) as handle:
            text = handle.read()
        assert text.count(old) == 1, (rel, old)
        self.write(rel, text.replace(old, new))
        if commit:
            git(self.repo, "commit", "-q", "-am", "edit")
            return git(self.repo, "rev-parse", "HEAD").strip()
        return None

    def run(self, *revs):
        self.runs += 1
        scratch = os.path.join(self.top, "scratch%d" % self.runs)
        r = subprocess.run([sys.executable, "-B", TOOL, "--scratch", scratch, "--repo", self.repo,
                            "--jobs", "2"] + list(revs), env=GIT_ENV,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        return r.returncode, r.stdout

    def __exit__(self, *exc):
        shutil.rmtree(self.top)


class ObjectIdentity(unittest.TestCase):

    def test_1_comment_edit_is_identical(self):
        with Fixture() as fx:
            b = fx.edit("src/a.cpp", "// the value a case edits", "// reworded, still a comment")
            code, out = fx.run(fx.base, b)
            self.assertEqual(code, 0, out)
            self.assertIn("release objects byte-identical: 2 of 2", out)
            self.assertIn("tune    objects byte-identical: 2 of 2", out)
            self.assertIn("src/ files whose text differs: 1", out)
            self.assertTrue(out.rstrip().endswith("OBJECT-IDENTITY: identical"), out)

    def test_2_release_token_is_different(self):
        with Fixture() as fx:
            b = fx.edit("src/a.cpp", "return twice(3);", "return twice(4);")
            code, out = fx.run(fx.base, b)
            self.assertEqual(code, 1, out)
            self.assertIn("release object src/CMakeFiles/fixture.dir/a.cpp.o differs", out)
            self.assertIn("tune    objects byte-identical: 2 of 2", out)
            self.assertIn("tokens of src/a.cpp differ", out)
            self.assertTrue(out.rstrip().endswith("OBJECT-IDENTITY: different"), out)

    def test_3_tune_token_is_different(self):
        with Fixture() as fx:
            b = fx.edit("src/a.cpp", "return twice(2);", "return twice(5);")
            code, out = fx.run(fx.base, b)
            self.assertEqual(code, 1, out)
            self.assertIn("release objects byte-identical: 2 of 2", out)
            self.assertIn("tune object src/CMakeFiles/fixture.dir/a.cpp.o differs", out)
            self.assertTrue(out.rstrip().endswith("OBJECT-IDENTITY: different"), out)

    def test_4_header_no_unit_includes_by_tokens(self):
        with Fixture() as fx:
            fx.edit("src/lonely.hpp", "return 7;", "return 8;", commit=False)
            code, out = fx.run(fx.base, "--worktree")
            self.assertEqual(code, 1, out)
            self.assertIn("release objects byte-identical: 2 of 2", out)
            self.assertIn("tune    objects byte-identical: 2 of 2", out)
            self.assertIn("tokens of src/lonely.hpp differ", out)
            self.assertTrue(out.rstrip().endswith("OBJECT-IDENTITY: different"), out)

    def test_5_line_moved_under_line_macro(self):
        with Fixture() as fx:
            b = fx.edit("src/l.cpp", "int fixture_line()\n", "// a comment line\nint fixture_line()\n")
            code, out = fx.run(fx.base, b)
            self.assertEqual(code, 1, out)
            self.assertIn("release object src/CMakeFiles/fixture.dir/l.cpp.o differs", out)
            self.assertNotIn("tokens of", out)

    def test_6_unit_on_one_side_only(self):
        with Fixture() as fx:
            fx.write("src/b.cpp", "int fixture_b() { return 1; }\n")
            git(fx.repo, "add", "src/b.cpp")
            git(fx.repo, "commit", "-q", "-m", "add a unit")
            b = git(fx.repo, "rev-parse", "HEAD").strip()
            code, out = fx.run(fx.base, b)
            self.assertEqual(code, 1, out)
            self.assertIn("release object src/CMakeFiles/fixture.dir/b.cpp.o on B only", out)
            self.assertIn("tune object src/CMakeFiles/fixture.dir/b.cpp.o on B only", out)
            self.assertIn("release objects byte-identical: 2 of 3", out)
            self.assertTrue(out.rstrip().endswith("OBJECT-IDENTITY: different"), out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
