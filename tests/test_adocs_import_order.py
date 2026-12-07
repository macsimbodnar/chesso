#!/usr/bin/env python3
"""No script the suite runs takes a module from adocs/data/ before the
standard library. S408.

WHY. The gate does not ask about untracked files under adocs/ (S404's D-a: a
step's evidence lies there untracked until the coordinator stages it), so an
untracked adocs/data/json.py is unseen by it. Python takes a module from the
first directory on `sys.path` that holds one, so a script run without `-I`
(its own directory first) or one that puts adocs/data/ first itself imports
that file as `json`, and the suite runs code no commit holds. S404 found two
such scripts run without `-I` by tests/CMakeLists.txt; S408 traced the fast
suite (strace over execve and openat) for every script under adocs/data/ it
runs or imports, and grepped those for `sys.path`.

WHAT IS HELD.
1. Every adocs/data/ script tests/CMakeLists.txt runs under python3 is run
   with `-I`, which leaves the script's directory off `sys.path`.
2. Every adocs/data/ script the suite runs or imports, as S408's trace found
   them (SUITE_SCRIPTS) and every one tests/CMakeLists.txt names, with the
   siblings each imports: its top level, run under `-I` in a sandbox copy
   holding a planted adocs/data/json.py, leaves `json` the standard
   library's. A script that needs its siblings appends adocs/data/ to
   `sys.path`, after the standard library, rather than inserting it first.
3. The shell scripts under adocs/data/ the suite runs (SUITE_SHELL) start
   python3 with `-I` and insert no directory first on `sys.path`.

Each reading is first shown able to see what it refuses: the CMake reading
finds S105's and S198's commands, the planted json is imported when its
directory is put first, and the shell reading finds a planted bare python3.

NOT HELD: scripts under adocs/data/ the suite does not run (S408's step file
excludes them); tools/ put first by S122_screen.py and S135_screen.py, where
an untracked file is the gate's to refuse (S404); a script the suite starts
through another interpreter variable than python3 (S380_stage.sh's
"$venv_python" -I, read by eye).

    test_adocs_import_order.py [<source root>]
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    ROOT = os.path.abspath(sys.argv.pop(1))

# The adocs/data/ scripts S408's trace saw the fast suite run or import, by
# whatever route: tests/CMakeLists.txt, a test's own code, a shell script.
SUITE_SCRIPTS = ("S024_pair_stats", "S105_pairs", "S122_screen", "S126_refit", "S135_screen",
                 "S152_gauntlet_reading", "S152_load_census", "S152_probe", "S152_select",
                 "S198_pairs", "S267_gauntlet_reading", "S331_measure", "S358_archive_table",
                 "S368_bounds", "S375_pooled", "S379_census", "S379_classify", "S379_oracle",
                 "S380_causes")
# The adocs/data/ shell scripts it ran.
SUITE_SHELL = ("S152_gauntlet_solve.sh", "S152_reading.sh", "S331_measure.sh", "S380_stage.sh")

# `COMMAND <interpreter> [-flags] ${CMAKE_SOURCE_DIR}/adocs/data/<script>.py`
CMAKE_RUN = re.compile(r"COMMAND\s+(\S+)((?:\s+-\w+)*)\s+\$\{CMAKE_SOURCE_DIR\}/adocs/data/(\w+)\.py")
SIBLING = re.compile(r"^\s*(?:import|from)\s+(S\d\w*)", re.M)
# python3 as a command word, not followed by -I. A comment line is skipped.
BARE_PYTHON = re.compile(r"(?:^|[\s\"'(;|&])python3(?=\s)(?!\s+-I\b)")
INSERT_FIRST = re.compile(r"sys\.path\.insert\(\s*0\s*,|sys\.path\[:0\]")

# Run as a module named other than __main__, so the script's top level runs
# and its main does not; then `json` as the script left it, and as a fresh
# import under the path it left.
PROBE = ("import runpy, sys\n"
         "runpy.run_path(sys.argv[1], run_name='s408_probe')\n"
         "held = sys.modules.get('json')\n"
         "sys.modules.pop('json', None)\n"
         "import json\n"
         "planted = [m for m in (held, json) if m is not None and getattr(m, 'planted', False)]\n"
         "print('planted' if planted else 'stdlib')\n")


def cmake_runs(text):
    """[(interpreter, flags, script)] for each adocs/data/ script the text runs."""
    return [(m.group(1), m.group(2).split(), m.group(3)) for m in CMAKE_RUN.finditer(text)]


def bare_lines(text):
    """[(line, text)] of each line that starts python3 without -I or puts a
    directory first on sys.path, comment lines skipped."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        if BARE_PYTHON.search(line) or INSERT_FIRST.search(line):
            found.append((number, line.strip()))
    return found


class Sandbox:
    """A temporary root holding copies of adocs/data/*.py and tools/*.py, the
    directories the suite's scripts import from, and a planted
    adocs/data/json.py."""

    def __enter__(self):
        self.root = tempfile.mkdtemp(prefix="chesso-import-order.")
        for directory in ("adocs/data", "tools"):
            os.makedirs(os.path.join(self.root, directory))
            for name in os.listdir(os.path.join(ROOT, directory)):
                if name.endswith(".py"):
                    shutil.copyfile(os.path.join(ROOT, directory, name),
                                    os.path.join(self.root, directory, name))
        self.data = os.path.join(self.root, "adocs", "data")
        with open(os.path.join(self.data, "json.py"), "w") as handle:
            handle.write("planted = True\n")
        return self

    def json_after(self, script):
        """'planted' or 'stdlib': `json` after `script`'s top level ran under -I."""
        result = subprocess.run([sys.executable, "-I", "-B", "-c", PROBE,
                                 os.path.join(self.data, script + ".py")],
                                cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                universal_newlines=True, timeout=60)
        if result.returncode != 0:
            return "failed: " + result.stderr.strip().splitlines()[-1]
        return result.stdout.strip()

    def __exit__(self, *exc):
        shutil.rmtree(self.root)


class AdocsImportOrder(unittest.TestCase):

    def test_1_cmake_runs_adocs_scripts_with_I(self):
        with open(os.path.join(ROOT, "tests", "CMakeLists.txt")) as handle:
            runs = cmake_runs(handle.read())
        scripts = [script for _, _, script in runs]
        # The reading sees the two commands S404 found.
        self.assertIn("S105_pairs", scripts)
        self.assertIn("S198_pairs", scripts)
        bare = ["%s %s" % (interpreter, script) for interpreter, flags, script in runs
                if "-I" not in flags]
        self.assertEqual(bare, [], "tests/CMakeLists.txt runs these adocs/data/ scripts without "
                         "-I, so each one's own directory is first on sys.path")

    def test_2_each_suite_script_leaves_json_the_standard_librarys(self):
        with open(os.path.join(ROOT, "tests", "CMakeLists.txt")) as handle:
            scripts = set(SUITE_SCRIPTS) | {s for _, _, s in cmake_runs(handle.read())}
        # Each one's siblings too, so a script one of them imports is asked.
        queue = sorted(scripts)
        while queue:
            path = os.path.join(ROOT, "adocs", "data", queue.pop() + ".py")
            with open(path, encoding="utf-8") as handle:
                for sibling in SIBLING.findall(handle.read()):
                    if sibling not in scripts and os.path.isfile(
                            os.path.join(ROOT, "adocs", "data", sibling + ".py")):
                        scripts.add(sibling)
                        queue.append(sibling)
        self.assertGreaterEqual(len(scripts), len(SUITE_SCRIPTS))
        with Sandbox() as box:
            # The plant is what a script putting adocs/data/ first imports.
            first = subprocess.run([sys.executable, "-I", "-B", "-c",
                                    "import sys; sys.path.insert(0, sys.argv[1]); import json; "
                                    "print(getattr(json, 'planted', False))", box.data],
                                   stdout=subprocess.PIPE, universal_newlines=True, timeout=60)
            self.assertEqual(first.stdout.strip(), "True",
                             "the planted json.py was not imported with its directory first")
            found = {script: box.json_after(script) for script in sorted(scripts)}
        wrong = ["%s: %s" % (script, what) for script, what in sorted(found.items())
                 if what != "stdlib"]
        self.assertEqual(wrong, [], "these adocs/data/ scripts, their top level run under -I, "
                         "import a planted adocs/data/json.py as json, or fail")

    def test_3_suite_shell_scripts_start_python_with_I(self):
        # The reading finds a bare python3 and an insert first.
        self.assertEqual(len(bare_lines("x=1\n  python3 \"$reader\" read\n# python3 x\n"
                                        "y=\"$(python3 -I a.py)\"\n"
                                        "python3 -I -c 'import sys; sys.path.insert(0, d)'\n")),
                         2)
        found = []
        for name in SUITE_SHELL:
            with open(os.path.join(ROOT, "adocs", "data", name), encoding="utf-8") as handle:
                found += ["%s:%d %s" % (name, line, text)
                          for line, text in bare_lines(handle.read())]
        self.assertEqual(found, [], "these lines of the shell scripts the suite runs start "
                         "python3 without -I or put a directory first on sys.path")


if __name__ == "__main__":
    unittest.main(verbosity=1)
