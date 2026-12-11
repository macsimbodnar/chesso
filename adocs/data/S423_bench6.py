#!/usr/bin/env python3
"""S423: the bench's nodes-per-second noise, six runs of one binary in a row.

    python3 -I -B adocs/data/S423_bench6.py BINARY [--runs N]

Runs `BINARY bench` N times (default 6) one after the other, reads the last
line of each (`<nodes> nodes <nps> nps`) and prints, with the commit the
binary's directory was built from (its generated build-info header, when one
is found beside it) and the one-minute load before and after: every run, the
mean, the sample standard deviation and the range, each also in percent of
the mean. Refuses, exit 1, when two runs report different node counts: a
noise figure is read only over the same work.

The caller runs it on a machine nothing else holds, at the nice value it
states (`ps -o ni` of this process is printed). Six runs of one binary are a
spread, not an A/A of two layouts: DEC-266's floor for a speed claim is the
session's A/A of two padded layouts, which this does not measure.
"""
import os
import re
import statistics
import subprocess
import sys
import time


def load():
    with open("/proc/loadavg") as f:
        return f.read().strip()


def stamp(binary):
    d = os.path.dirname(os.path.abspath(binary))
    for _ in range(4):
        h = os.path.join(d, "generated", "chesso_build_info.hpp")
        if os.path.exists(h):
            m = re.search(r'COMMIT\s+"([^"]*)"', open(h).read())
            return m.group(1) if m else "unreadable"
        d = os.path.dirname(d)
    return "not found"


def main(argv):
    if not argv or argv[0].startswith("-"):
        raise SystemExit(__doc__)
    binary, runs = argv[0], 6
    if argv[1:3] and argv[1] == "--runs":
        runs = int(argv[2])
    nice = subprocess.run(["ps", "-o", "ni=", "-p", str(os.getpid())], stdout=subprocess.PIPE).stdout.decode().strip()
    print("binary %s, built from commit %s" % (binary, stamp(binary)))
    print("nice of this process (ps -o ni): %s" % nice)
    print("before %s  load %s" % (time.strftime("%H:%M:%S"), load()))
    nodes, nps = set(), []
    for k in range(1, runs + 1):
        out = subprocess.run([binary, "bench"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode()
        last = [line for line in out.splitlines() if line.strip()][-1]
        m = re.fullmatch(r"(\d+) nodes (\d+) nps", last.strip())
        if not m:
            print("run %d: unreadable last line %r" % (k, last))
            return 1
        nodes.add(int(m.group(1)))
        nps.append(int(m.group(2)))
        print("run %d  %s nodes  %s nps" % (k, m.group(1), m.group(2)))
    print("after  %s  load %s" % (time.strftime("%H:%M:%S"), load()))
    if len(nodes) != 1:
        print("node counts differ: %s" % sorted(nodes))
        return 1
    mean = statistics.mean(nps)
    sd = statistics.stdev(nps) if len(nps) > 1 else 0.0
    rng = max(nps) - min(nps)
    print("nodes %d every run; mean %.0f nps, sd %.0f (%.2f %%), range %d (%.2f %%)" % (
        nodes.pop(), mean, sd, 100.0 * sd / mean, rng, 100.0 * rng / mean))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
