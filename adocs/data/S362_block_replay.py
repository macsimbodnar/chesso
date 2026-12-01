#!/usr/bin/env python3
"""S362: every DEC-220 block in `git log` through tools/gate.sh's own check.

S362 made the gate compare a block's numbers with the last result of the log
it names (2026-12-01_tools_methods-F08), and its accepts ask that the blocks
already in history still pass. History is never rewritten, so a block the new
check refused would be a verdict the gate calls wrong with no way to correct
it; that is what this replay is for.

It runs the gate itself, not a second reading of the rule. For every commit
whose message carries an `SPRT |` line, a scratch repository gets the log the
block names, byte for byte as it is in that commit's own tree -- and, for a
working-tree candidate `cand <sha>+<hex>`, the file under adocs/data/ of that
tree whose blob id starts with <hex> -- staged under the same paths. The gate
is then run in `--message` mode over the commit's message, with cmake, ctest
and clang-format.sh stubbed green and a build/src/chesso that prints the
message's own `Bench:` total, so only the block decides. A pass is exit 0, the
`SPRT block checked:` line, and GATE-DONE last.

Three controls per block, so a pass cannot be the check not running: the same
message with its verdict turned (H1 to H0, H0 and none to H1), with its Elo
estimate raised by 0.01, and with the upper bound of its `{e0, e1}` pair raised
by 1 (compared since S362's fast check). Each must be refused, naming the field. No engine is
built, nothing is written outside a temporary directory, and the repository's
own index and worktree are only read.

    python3 adocs/data/S362_block_replay.py [--gate tools/gate.sh] > out.txt

Run from the repository root; exits 1 when any block fails or any control
passes. The output of the completing tree is S362_block_replay.txt.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

STUB_TOTAL_DEFAULT = "12345"


def git(*args, cwd=None, check=True):
    return subprocess.run(["git", *args], cwd=cwd, check=check,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def write(path, data, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    os.chmod(path, mode)


def block_commits():
    out = git("log", "--format=%H", "HEAD").stdout.decode().split()
    found = []
    for sha in out:
        message = git("log", "-1", "--format=%B", sha).stdout.decode()
        if any(line.startswith("SPRT |") for line in message.splitlines()):
            found.append((sha, message))
    return found


def field(message, name):
    for line in message.splitlines():
        if line.startswith(name + " |"):
            return line
    return None


def sandbox(root, gate, message, sha):
    """A scratch repository holding what the gate reads of commit <sha>."""
    repo = os.path.join(root, "repo")
    stub = os.path.join(root, "stub")
    shutil.rmtree(repo, ignore_errors=True)
    shutil.rmtree(stub, ignore_errors=True)
    os.makedirs(stub)
    for name in ("cmake", "ctest"):
        write(os.path.join(stub, name), b"#!/bin/sh\nexit 0\n", 0o755)
    write(os.path.join(repo, "clang-format.sh"), b"#!/bin/sh\nexit 0\n", 0o755)
    with open(gate, "rb") as handle:
        write(os.path.join(repo, "tools", "gate.sh"), handle.read(), 0o755)
    bench = re.search(r"^Bench: ([0-9]+)$", message, re.M)
    total = bench.group(1) if bench else STUB_TOTAL_DEFAULT
    write(os.path.join(repo, "build", "src", "chesso"),
          ("#!/bin/sh\ncat > /dev/null\necho 'bestmove e2e4'\n"
           "echo '%s nodes 999 nps'\n" % total).encode(), 0o755)
    for name, tune in (("build", "OFF"), ("build-tune", "ON")):
        write(os.path.join(repo, name, "CMakeCache.txt"),
              ("CMAKE_BUILD_TYPE:STRING=Release\nCHESSO_TUNE:BOOL=%s\n"
               "CMAKE_HOME_DIRECTORY:INTERNAL=%s\n" % (tune, repo)).encode())
    write(os.path.join(repo, ".gitignore"), b"build\nbuild-tune\n")
    git("init", "-q", cwd=repo)
    git("config", "user.email", "replay@example.invalid", cwd=repo)
    git("config", "user.name", "replay", cwd=repo)
    git("add", ".gitignore", "clang-format.sh", "tools/gate.sh", cwd=repo)
    # The parent a `No functional change` line is read against.
    git("commit", "-q", "-m", "replay base\n\nBench: %s" % total, cwd=repo)

    staged = []
    log_path = field(message, "Log").split("| ", 1)[1]
    write(os.path.join(repo, log_path),
          git("show", "%s:%s" % (sha, log_path)).stdout)
    staged.append(log_path)
    cand = re.match(r"^SPRT \| cand ([0-9a-f+]+) vs", field(message, "SPRT")).group(1)
    if "+" in cand:
        hexid = cand.split("+", 1)[1]
        listing = git("ls-tree", "-r", sha, "--", "adocs/data").stdout.decode()
        for row in listing.splitlines():
            meta, path = row.split("\t", 1)
            if meta.split()[2].startswith(hexid):
                write(os.path.join(repo, path),
                      git("show", "%s:%s" % (sha, path)).stdout)
                staged.append(path)
                break
    git("add", "--", *staged, cwd=repo)
    return repo, stub, log_path


def run_gate(repo, stub, message):
    msg = os.path.join(os.path.dirname(repo), "message.txt")
    with open(msg, "w") as handle:
        handle.write(message)
    env = dict(os.environ)
    env["PATH"] = stub + os.pathsep + env.get("PATH", "")
    proc = subprocess.run(["./tools/gate.sh", "--message", msg], cwd=repo,
                          env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT)
    lines = proc.stdout.decode(errors="replace").strip().splitlines()
    return proc.returncode, lines


def turn_verdict(message):
    def flip(match):
        to = {"H1": "H0", "H0": "H1", "none": "H1"}[match.group(2)]
        return match.group(1) + to
    return re.sub(r"^(LLR \| .* -> )(H1|H0|none)$", flip, message, flags=re.M)


def raise_elo(message):
    def bump(match):
        text = match.group(2)
        places = len(text.split(".")[1]) if "." in text else 0
        value = float(text) + 0.01
        return match.group(1) + ("%.*f" % (max(places, 2), value))
    return re.sub(r"^(Elo \| )([-+]?[0-9]+(?:\.[0-9]+)?)", bump, message,
                  count=1, flags=re.M)


def raise_elo1(message):
    def bump(match):
        return "%s%g%s" % (match.group(1), float(match.group(2)) + 1, match.group(3))
    return re.sub(r"^(SPRT \| .*, \{-?[0-9.]+, )(-?[0-9.]+)(\} nElo)$", bump,
                  message, flags=re.M)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate", default="tools/gate.sh")
    args = parser.parse_args()
    gate = os.path.abspath(args.gate)

    commits = block_commits()
    head = git("rev-parse", "--short", "HEAD").stdout.decode().strip()
    print("# S362 block replay: %d commits carrying an 'SPRT |' line in "
          "git log from %s, each run through %s --message" %
          (len(commits), head, args.gate))
    print("# columns: commit, verdict, log, original, verdict turned, "
          "Elo + 0.01, elo1 + 1")
    bad = 0
    root = tempfile.mkdtemp(prefix="chesso-s362-replay.")
    try:
        for sha, message in reversed(commits):
            repo, stub, log_path = sandbox(root, gate, message, sha)
            verdict = field(message, "LLR").rsplit("-> ", 1)[1]

            status, lines = run_gate(repo, stub, message)
            passed = (status == 0 and lines and lines[-1].startswith("GATE-DONE")
                      and any(l.startswith("SPRT block checked:") for l in lines))
            original = "pass" if passed else "FAIL " + (lines[-1] if lines else "")

            controls = []
            for turned, name in ((turn_verdict(message), "verdict"),
                                 (raise_elo(message), "Elo"),
                                 (raise_elo1(message), "elo1")):
                status, lines = run_gate(repo, stub, turned)
                refused = (status != 0 and lines and
                           lines[-1].startswith("GATE-FAILED: the block's %s is [" % name))
                controls.append("refused" if refused else
                                "NOT REFUSED " + (lines[-1] if lines else ""))
            if not passed or any(not c.startswith("refused") for c in controls):
                bad += 1
            print("%s %-5s %-44s %-5s %s %s %s" %
                  (sha[:7], verdict, log_path, original, *controls))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    print("# %d of %d blocks pass with all three controls refused" %
          (len(commits) - bad, len(commits)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
