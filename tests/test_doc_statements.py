#!/usr/bin/env python3
"""The gate on `tools/doc_statement_check.py`. S433.

Two halves. `test_tree` runs the check over the four documents as they stand
and prints how many statements it checked of each form: a false statement, a
stale exception or a form that recognised nothing is red there. The planted
cases write one document into a temporary directory, run the check over that
file alone and assert the verdict, so a recogniser that stopped firing cannot
hide behind a green tree: each form is shown to flag a false statement and to
pass a true one.

Planted statements resolve against this checkout: `tools/plan_prose_check.py`
and its `--params`, `fastchess.sh`'s `REF` defaulting to `HEAD`, `Hash` at 16
in `tests/test_uci_surface.cpp`'s golden. If one of those moves, this test
goes red and the planted text is the fix. Standard library, under a second.
"""

import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
for _name in subprocess.run(["git", "rev-parse", "--local-env-vars"], check=True,
                            stdout=subprocess.PIPE, universal_newlines=True).stdout.split():
    os.environ.pop(_name, None)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(ROOT, "tools", "doc_statement_check.py")

_spec = importlib.util.spec_from_file_location("doc_statement_check", CHECKER)
MODULE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MODULE)


def run_main(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = MODULE.main(argv)
    return code, out.getvalue()


class Planted(unittest.TestCase):
    def run_on(self, body, listing=True, env=None):
        """Exit code and output of the check over one planted document."""
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "planted.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
            argv = ([path, "--list"] if listing else [path])
            r = subprocess.run([sys.executable, "-B", CHECKER] + argv, cwd=ROOT,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               universal_newlines=True, env=env)
        return r.returncode, r.stdout

    def assert_false(self, body, form, text, env=None):
        code, out = self.run_on(body, env=env)
        self.assertEqual(code, 1, out)
        self.assertIn("FALSE %s %s --" % (form, text), out)
        self.assertIn("NOT_ABOUT_THE_TREE in tools/doc_statement_check.py", out)

    def assert_true(self, body, form, text):
        code, out = self.run_on(body)
        self.assertEqual(code, 0, out)
        self.assertIn("true  %s %s" % (form, text), out)

    def assert_unread(self, body, counts="FLAG 0, PATH 0, VAR 0, OPTION 0"):
        code, out = self.run_on(body)
        self.assertEqual(code, 0, out)
        self.assertIn("checked: %s;" % counts, out)

    # --- FLAG ---------------------------------------------------------------

    def test_flag_absent_from_the_tool_is_false(self):
        self.assert_false("```bash\ntools/plan_prose_check.py --no-such-flag\n```\n",
                          "FLAG", "tools/plan_prose_check.py --no-such-flag")

    def test_flag_after_interpreter_wrapper_and_continuation_is_read(self):
        self.assert_false("```\nnice -n 10 python3 -I -B tools/plan_prose_check.py \\\n"
                          "    --params --nope   # comment --also-not\n```\n",
                          "FLAG", "tools/plan_prose_check.py --nope")

    def test_program_not_in_the_tree_is_false(self):
        self.assert_false("```\ntools/no_such_tool.py --out x\n```\n",
                          "FLAG", "tools/no_such_tool.py")

    def test_flag_of_a_built_tool_is_read_from_its_source(self):
        self.assert_false("```\n./build/tools/mate_trace --fen x --no-such-flag\n```\n",
                          "FLAG", "build/tools/mate_trace --no-such-flag")
        self.assert_true("```\n./build/tools/mate_trace --fen x\n```\n",
                         "FLAG", "build/tools/mate_trace --fen")

    def test_flag_named_only_in_comments_is_false(self):
        """`tools/datagen.cpp` names `--allow-tactical` in comments only and
        refuses it; a flag counts only as a string literal or a case pattern."""
        self.assert_false("```\nbuild/tools/datagen --out x --allow-tactical 1\n```\n",
                          "FLAG", "build/tools/datagen --allow-tactical")

    def test_a_doctest_binary_flags_are_not_read(self):
        self.assert_unread("```\nbuild/tests/test_movegen --test-case=\"x\" --success\n```\n")

    def test_flag_present_is_true(self):
        self.assert_true("```\ncd tests && tools/plan_prose_check.py --params\n```\n",
                         "FLAG", "tools/plan_prose_check.py --params")

    def test_flag_outside_a_fence_and_foreign_programs_are_not_read(self):
        """The inline command's path is a PATH statement, its flag nothing."""
        self.assert_unread("Run `tools/plan_prose_check.py --no-such-flag`.\n\n"
                           "```\ncmake --no-such-flag\ngit --nope\n```\n",
                           "FLAG 0, PATH 1, VAR 0, OPTION 0")

    # --- PATH ---------------------------------------------------------------

    def test_absent_path_is_false(self):
        self.assert_false("See `tools/no_such_file.py` for it.\n",
                          "PATH", "tools/no_such_file.py")

    def test_tracked_path_and_build_target_are_true(self):
        self.assert_true("See `./tools/plan_prose_check.py:12`.\n",
                         "PATH", "tools/plan_prose_check.py")
        self.assert_true("The binary `tools/mate_trace` is built.\n",
                         "PATH", "tools/mate_trace")

    def test_the_callers_excludes_do_not_hide_a_path(self):
        """Only a tracked `.gitignore` makes a path the machine's: not the
        caller's global excludes file, at its XDG default or configured."""
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "git"))
            with open(os.path.join(d, "git", "ignore"), "w") as fh:
                fh.write("*.log\n")
            with open(os.path.join(d, "config"), "w") as fh:
                fh.write("[core]\n\texcludesFile = %s\n" % os.path.join(d, "git", "ignore"))
            body = "The run's log is `adocs/data/S999_missing_run.log`.\n"
            xdg = dict(os.environ, XDG_CONFIG_HOME=d)
            xdg.pop("GIT_CONFIG_GLOBAL", None)
            configured = dict(os.environ, GIT_CONFIG_GLOBAL=os.path.join(d, "config"))
            for name, env in (("XDG default", xdg), ("core.excludesFile", configured)):
                with self.subTest(name):
                    self.assert_false(body, "PATH", "adocs/data/S999_missing_run.log", env)

    def test_a_callers_directory_pattern_does_not_shadow_the_tracked_one(self):
        """check-ignore -v prints only the winning pattern, and a caller's
        `books/` wins over the tracked `books/*.epd` for `books/x.epd`; with
        the caller's excludes file read, the path would read FALSE."""
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "git"))
            with open(os.path.join(d, "git", "ignore"), "w") as fh:
                fh.write("books/\n")
            env = dict(os.environ, XDG_CONFIG_HOME=d)
            env.pop("GIT_CONFIG_GLOBAL", None)
            code, out = self.run_on("The book `books/no_such.epd`.\n", env=env)
        self.assertEqual(code, 0, out)
        self.assertIn("checked: FLAG 0, PATH 0, VAR 0, OPTION 0;", out)

    def test_only_a_tracked_gitignore_ignores(self):
        """The records `check-ignore -v -z` prints: a tracked `.gitignore`'s
        pattern counts; `.git/info/exclude`, an excludes file and a `!`
        pattern do not."""
        records = "\0".join([
            ".gitignore", "19", ".tuning/*", ".tuning/run/log.txt",
            ".git/info/exclude", "7", "*.log", "adocs/data/a.log",
            "/home/x/.config/git/ignore", "1", "*.log", "adocs/data/b.log",
            ".gitignore", "20", "!.tuning/*.py", ".tuning/kept.py", ""])
        self.assertEqual(MODULE.tracked_ignores(records, {".gitignore"}),
                         {".tuning/run/log.txt"})

    def test_placeholders_globs_ignored_and_machine_paths_are_not_read(self):
        self.assert_unread("`adocs/plan_done/S<nnn>_*.md`, `tools/<x>.py`, "
                           "`.tuning/no_such_run/log.txt`, `build/no/such`, "
                           "`~/.venv/x/bin/python`, `/usr/games/x`, `no_slash.py`, "
                           "`tests/doctest/no/such.h`.\n")

    # --- VAR ----------------------------------------------------------------

    def test_stated_default_unlike_the_script_is_false(self):
        self.assert_false("```\n./fastchess.sh --fast\n```\n\n"
                          "`REF` defaults to `HEAD~1`.\n", "VAR", "REF=HEAD~1")

    def test_stated_default_like_the_script_is_true(self):
        self.assert_true("```\n./fastchess.sh --fast\n```\n\n"
                         "`REF` defaults to `HEAD`.\n", "VAR", "REF=HEAD")

    def test_a_bare_value_is_read_whole(self):
        self.assert_false("```\n./fastchess.sh\n```\n\n`REF` defaults to HEAD~3.\n",
                          "VAR", "REF=HEAD~3")

    def test_a_value_by_default_after_the_variable_is_read(self):
        """`DEV_MANUAL.md`'s `RELAY_PYTHON` sentence: `~/` stands for `$HOME/`."""
        lead = "```\n./fastchess.sh\n```\n\n`RELAY_PYTHON` names the python, "
        self.assert_false(lead + "`~/other/python` by default.\n",
                          "VAR", "RELAY_PYTHON=~/other/python")
        self.assert_true(lead + "`~/.venv/chess/bin/python` by default.\n",
                         "VAR", "RELAY_PYTHON=~/.venv/chess/bin/python")

    def test_a_value_by_default_under_a_place_is_not_read(self):
        """"under `.tuning/` by default" names where the default lies, not the
        default: `OUT` is `$repo/.tuning/sprt_...` in `fastchess.sh`."""
        for word in ("under", "in", "below"):
            with self.subTest(word):
                self.assert_unread("```\n./fastchess.sh\n```\n\n`OUT` names the run "
                                   "directory, %s `.tuning/` by default.\n" % word,
                                   "FLAG 0, PATH 1, VAR 0, OPTION 0")

    def test_no_script_named_with_several_holders_is_false(self):
        self.assert_false("`REF` defaults to `HEAD`.\n", "VAR", "REF=HEAD")

    def test_a_root_variable_and_a_placeholder_match(self):
        """`$root/build` read as `build/`."""
        self.assert_true("`adocs/data/S126_refit.sh`: `BUILD` (default `build/`).\n",
                         "VAR", "BUILD=build/")

    # --- OPTION -------------------------------------------------------------

    def test_option_line_unlike_the_engine_is_false(self):
        self.assert_false("```\noption name Hash type spin default 32 min 1 max 4096\n```\n",
                          "OPTION", "Hash=32")

    def test_option_table_row_unlike_the_engine_is_false(self):
        self.assert_false("| `Hash` | spin | 32 | 1 to 4096 | size |\n",
                          "OPTION", "Hash=32")

    def test_option_prose_unlike_the_engine_is_false(self):
        self.assert_false("`Hash` at its default 32.\n", "OPTION", "Hash=32")
        self.assert_false("`OwnBook` (check, default true).\n", "OPTION", "OwnBook=true")

    def test_option_statements_like_the_engine_are_true(self):
        # GOLDEN (DEC-142): 16, `Hash`'s default. Re-derive with
        #   printf 'uci\nquit\n' | ./build/src/chesso | grep '^option name Hash'
        # which test_uci_surface holds equal to its `expected_option_lines`.
        self.assert_true("`Hash` at its default 16.\n", "OPTION", "Hash=16")
        self.assert_true("option name Book File type string default <embedded>\n",
                         "OPTION", "Book File=<embedded>")

    # --- the rules around the forms -----------------------------------------

    def test_a_skipped_section_is_not_read(self):
        body = ("## Open items\n\n`tools/no_such_file.py`\n\n"
                "## Next\n\n`tools/no_such_other.py`\n")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "planted.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
            rel = os.path.relpath(path, ROOT)
            saved = MODULE.SKIPPED_SECTIONS
            MODULE.SKIPPED_SECTIONS = ((rel, "Open items"),)
            try:
                code, out = run_main([path])
            finally:
                MODULE.SKIPPED_SECTIONS = saved
        self.assertEqual(code, 1, out)
        self.assertIn("tools/no_such_other.py", out)
        self.assertNotIn("tools/no_such_file.py", out)

    def test_an_exception_that_matches_nothing_fails(self):
        saved = MODULE.NOT_ABOUT_THE_TREE
        MODULE.NOT_ABOUT_THE_TREE = saved + (
            ("MANUAL.md", "PATH", ("tools/never_named_anywhere.py",), "planted"),)
        try:
            code, out = run_main([])
        finally:
            MODULE.NOT_ABOUT_THE_TREE = saved
        self.assertEqual(code, 1, out)
        self.assertIn("STALE exception PATH tools/never_named_anywhere.py", out)
        self.assertIn("remove it from NOT_ABOUT_THE_TREE in tools/doc_statement_check.py", out)

    def test_a_form_that_recognises_nothing_fails(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "planted.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("Only `tools/plan_prose_check.py` here.\n")
            saved = MODULE.DOCS
            MODULE.DOCS = (path,)
            try:
                code, out = run_main([])
            finally:
                MODULE.DOCS = saved
        self.assertEqual(code, 1, out)
        for form in ("FLAG", "VAR", "OPTION"):
            self.assertIn("EMPTY %s" % form, out)
        self.assertIn("in a form the docstring of tools/doc_statement_check.py lists", out)
        self.assertNotIn("EMPTY PATH", out)


class Outside(unittest.TestCase):
    def test_outside_a_repository_it_says_so(self):
        """An export with no `.git` cannot tell a tracked file: the check says
        it needs a checkout and exits 2, rather than a traceback."""
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "tools"))
            for name in ("doc_statement_check.py", "plan_prose_check.py"):
                shutil.copy(os.path.join(ROOT, "tools", name), os.path.join(d, "tools"))
            r = subprocess.run([sys.executable, "-B", os.path.join(d, "tools",
                                                                   "doc_statement_check.py")],
                               cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               universal_newlines=True)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("needs a git checkout", r.stdout)
        self.assertNotIn("Traceback", r.stdout)


class Tree(unittest.TestCase):
    def test_tree(self):
        """The four documents as they stand: every statement true or excepted,
        every exception used, every form matching something."""
        code, out = run_main([])
        sys.stdout.write(out)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
