#!/usr/bin/env python3
"""S347: the workstation's machine-hours as used, by day, 2026-10-08 to S267's gauntlet.

    nice -n 19 python3 -I adocs/data/S347_machine_hours.py > adocs/data/S347_machine_hours.txt

Run from any checkout of the repository on the workstation. Stdlib only, no build, no engine, no game.
It reads `git log` through `tools/ledger.py`, the committed verdict logs' first and last 64 KB, file
times and the first and last 64 KB of consoles under the main tree's `.tuning/` and under every live
worktree's, and `journalctl` read-only. It never reads a PGN, and writes nothing but stdout.

THE WINDOW is 2026-10-08 00:00 (the day of the plan's rewrite, `629d0b3`) to 2026-12-01 02:52:32, the
stamp of S267's gauntlet directory: S267's runs are S267's and S346's to count. Times are the
workstation's local time, UTC+2 until 2026-10-25 01:00 UTC and UTC+1 after, as every stamp read here
carries it; a day is a local calendar day.

WHAT IS COUNTED, BY CLASS. A run is an interval with a start and an end read from the evidence; a day's
hours in a class are the union of that class's intervals on that day, and `busy` is the union of every
class, so two records of one run never count twice.

  verdict   every DEC-220 result block in `git log` (`tools/ledger.read_commits`, imported, not
            re-parsed), start from the run directory stamp its committed `Log |` file names, end at
            start plus the block's `Wall |`; a run with a committed `<log stem>_segments.txt` (DEC-362's
            resumed runs) is placed by that file's segment lines instead. Recovered whole.
  lane      SPSA lanes and S124's P1 instrument.
  datagen   corpus generation, top-ups, merges, the split and its compare, S331's measurement.
  screen    DEC-259 screens and fits, the fit's application, S122's void screen and its margin runs.
  timing    the families' cost runs (DEC-266 timings) and the speed steps' timings.
  reading   drift points and 32+0.32 readings that are not verdicts.
  aa        DEC-143 A/A runs.
  void      a match started and voided: not in the ledger, and machine time all the same.
  rating    rating.sh runs.
  tooling   gates, mutation runs, gate_extra, debug self-play and sweeps that left a pid file.

HOW A NON-VERDICT RUN IS READ, in this order of preference (the `how` column names which):

  stamp     a run directory named `<name>_YYYYMMDD_HHMMSS` (fastchess.sh, rating.sh, the lane): start
            from the name, end at the newest file directly inside it.
  pid       a detached launch's `<base>.pid` (the WATCHERS rule writes one): start at its mtime, end
            at the newest of `<base>.console`, `<base>.log`, `<base>.out`. Found by walking every
            `.tuning/`, not listed by hand. Skipped: a pid named `*sprt*` (its verdict is above, or
            its void run has a stamped directory), a pid whose stamped directory sits beside it, a
            pid an INVENTORY entry covers, and a pid with no end file (listed at the foot; those
            under a `smoke/` directory are a test's fixtures and only counted).
  started   a console whose head carries `started <ISO>`: end at its mtime.
  total     a match console's `Total Time: H:MM:SS`: start at its mtime less that.
  file      start at a named file's mtime (written as the run began), end at the console's mtime.
  span      a run directory with no stamp, console or pid: its files' mtimes, split into sessions
            wherever two consecutive writes are more than 45 minutes apart. A session starts at its
            first write, after the run began, so a span undercounts by the time before that write.
  step      a step file's own stamp, where the console is gone. Estimated, and marked so.

WHAT IS NOT COUNTED is printed at the foot: gate logs with no pid file (their number and an estimate
from the pid-indexed gates' median, kept out of every total), pids with no end file, and the classes
of run this cannot see at all.

LINUX UP comes from `journalctl --list-boots` and, per boot, the last entry's realtime less its
monotonic clock, not the first entry's realtime: no suspend in the window, and some boots read the
hardware clock ahead until time sync, which the first entry carries. A wait in the kernel's first
minute (a passphrase prompt before the root mounts) is taken off the start. A boot's end is its last
journal entry, so a boot that ended without a shutdown (S082's power cut) reads short: Linux up is a
floor. A machine without the journal prints that section empty and says so.

NIGHTS AND DAYS split each day at 08:00 and 20:00 through 2026-11-13: per half, Linux up, busy, busy
without tooling, and the verdicts that ended in it -- a resumed run's last segment, its earlier
segments' ends being stops at shutdown (DEC-362), counted apart; then the halves the machine was up whole.
"""

import bisect
import datetime as dt
import json
import os
import re
import statistics
import subprocess
import sys

DATA = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(DATA))
sys.path.insert(0, os.path.join(REPO, "tools"))
import ledger  # noqa: E402  tools/ledger.py: the verdict rows, parsed once, there

UTC = dt.timezone.utc
CEST = dt.timezone(dt.timedelta(hours=2))
CET = dt.timezone(dt.timedelta(hours=1))
DST_END = dt.datetime(2026, 10, 25, 1, 0, tzinfo=UTC).timestamp()

GAP = 45 * 60          # a span's session break
CHUNK = 65536          # how much of a file's head and tail is read

CLASSES = ("verdict", "lane", "datagen", "screen", "timing", "reading", "aa", "void", "rating",
           "tooling")


def local(t):
    return dt.datetime.fromtimestamp(t, CEST if t < DST_END else CET)


def from_local(text):
    """`YYYY-MM-DD[T ]HH:MM:SS` in the workstation's local time, or with its own offset."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})(?: ?([+-])(\d{2}):?(\d{2}))?",
                 text)
    if not m:
        raise ValueError("not a time: %r" % text)
    naive = dt.datetime(*[int(x) for x in m.groups()[:6]])
    if m.group(7):
        sign = 1 if m.group(7) == "+" else -1
        off = dt.timedelta(hours=int(m.group(8)), minutes=int(m.group(9))) * sign
        return naive.replace(tzinfo=dt.timezone(off)).timestamp()
    t = naive.replace(tzinfo=CEST).timestamp()
    return t if t < DST_END else naive.replace(tzinfo=CET).timestamp()


def from_stamp(name):
    m = re.search(r"_(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})(?:$|\.)", name)
    return from_local("%s-%s-%sT%s:%s:%s" % m.groups()) if m else None


WINDOW = (from_local("2026-10-08T00:00:00"), from_local("2026-12-01T02:52:32"))


def show(t):
    return local(t).strftime("%Y-%m-%d %H:%M")


def hm(seconds):
    seconds = int(round(seconds))
    return "%d h %02d m" % (seconds // 3600, seconds % 3600 // 60)


def git(*args):
    return subprocess.check_output(["git", "-C", REPO] + list(args), universal_newlines=True)


def head_tail(path):
    """The first and last CHUNK bytes as text, overlapping in a small file; never a large file whole."""
    with open(path, "rb") as handle:
        first = handle.read(CHUNK)
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        handle.seek(max(size - CHUNK, 0))
        last = handle.read(CHUNK)
    return first.decode("utf-8", "replace"), last.decode("utf-8", "replace")


def mtime(path):
    return os.stat(path).st_mtime


# ---------------------------------------------------------------- where the evidence lives

MAIN = os.path.dirname(os.path.abspath(os.path.join(REPO, git("rev-parse", "--git-common-dir")
                                                    .strip())))
TUNING = os.path.join(MAIN, ".tuning")


def worktree_tunings():
    out, roots = git("worktree", "list", "--porcelain"), []
    for line in out.splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):]
            if "/.ref-builds/" not in path and os.path.isdir(os.path.join(path, ".tuning")):
                roots.append(os.path.join(path, ".tuning"))
    return sorted(set(roots), key=lambda p: (p != TUNING, p))


def t_path(rel):
    """Relative to the main tree's .tuning/, or `wt:<worktree directory>/<path>` for a live
    worktree's, the worktrees being the main tree's siblings."""
    if rel.startswith("wt:"):
        name, _, rest = rel[3:].partition("/")
        return os.path.join(os.path.dirname(MAIN), name, ".tuning", rest)
    return os.path.join(TUNING, rel)


# ---------------------------------------------------------------- verdicts, from git

def verdicts():
    runs = []
    committed = dict(line.split() for line in git("log", "--format=%H %ct").splitlines())
    for row in ledger.read_commits(repo=REPO):
        if int(committed[row["commit"]]) < WINDOW[0]:
            continue   # older verdicts' logs predate the stamped run directory
        log = os.path.join(REPO, row["source"])
        first, last = head_tail(log)
        stamps = sorted(set(re.findall(r"\b(?:sprt|ltc|aa|drift)_s[0-9a-z]+_\d{8}_\d{6}",
                                       first + last)))
        if len(stamps) != 1:
            raise SystemExit("%s names %d run directories, expected one" % (row["source"], len(stamps)))
        start = from_stamp(stamps[0])
        if start < WINDOW[0]:
            continue
        segments_file = log[:-len("_sprt.log")] + "_segments.txt"
        what = "%s, %s" % (row["run"], row["what"])
        if os.path.exists(segments_file):
            with open(segments_file) as handle:
                lines = [l for l in handle if re.match(r"segment \d+: \d+ games, file positions", l)]
            for i, line in enumerate(lines, 1):
                m = re.search(r"started (\S+ \S+) to (\S+ \S+)(?:, last end (\S+ \S+))?", line)
                a, b = from_local(m.group(1)), from_local(m.group(3) or m.group(2))
                # only the last segment ends the verdict; an earlier one ended at a shutdown stop
                stop = i < len(lines)
                r = run("verdict", what, a, b, "segment %d of %d%s, %s" % (
                    i, len(lines), ", stopped at shutdown (DEC-362)" if stop else "",
                    os.path.relpath(segments_file, REPO)))
                r["stop"] = stop
                runs.append(r)
        else:
            runs.append(run("verdict", what, start, start + row["seconds"],
                            "stamp %s + Wall %s" % (stamps[0], row["wall"])))
    return runs


def run(cls, what, start, end, how, estimated=False):
    return {"cls": cls, "what": what, "start": start, "end": end, "how": how, "est": estimated}


# ---------------------------------------------------------------- the hand inventory

# What the pid walk cannot find, each read from its own evidence. `covers` names the pid files an
# entry replaces, relative to .tuning/.
INVENTORY = [
    # DEC-143 A/As
    ("aa", "S272: A/A after the bare-FEN relay", ("stamp", "s272_aa_20261011_022022"), ()),
    ("aa", "S124: A/A before the family's SPRT", ("total", "aa_s124_20261112.console"), ()),
    # readings that are not verdicts
    ("reading", "S261: drift point after the lane", ("stamp", "s261_drift_20261014_042905"), ()),
    ("reading", "S261: 32+0.32 reading after the lane", ("stamp", "s261_ltc_20261014_052930"), ()),
    ("reading", "S099: 32+0.32 estimate before S283", ("stamp", "s099_ltc_20261014_175838"), ()),
    ("reading", "drift point at S118's landing, against 1680439", ("stamp", "s118_drift_20261101_002437"),
     ()),
    # matches started and voided
    ("void", "S261: drift point launched from a dirty tree, aborted",
     ("stamp", "s261_drift_20261014_042832.aborted_dirty"), ()),
    ("void", "S111: first launch, no game", ("stamp", "sprt_s111_20261021_233404"), ()),
    ("void", "S136: SPRT voided (DEC-323), 3 h 02 m of games",
     ("stamp", "sprt_s136_20261027_131508"), ()),
    # lanes
    ("lane", "S261: the search block's SPSA lane", ("stamp", "spsa_s261_20261013_123913"), ()),
    ("lane", "S124: P1's instrument, `../chesso-s124spsa` (worktree removed)",
     ("step", "2026-11-11T20:47:00", "2026-11-11T22:40:00",
      "adocs/plan_done/S124_endgame_scaling_factors.md, '2026-11-11: P1's reading': 20:47 to 22:40"), ()),
    # rating
    ("rating", "S264: smoke gauntlet of the two new anchors (worktree removed)",
     ("step_dur", 1663, "coord/S264_files/step.diff",
      "adocs/plan_done/S264_rating_anchors_above_3000.md deviation 11: 1663 s; placed to end at "
      "the step's hand-over files"), ()),
    # datagen
    ("datagen", "S082: pool part 1, cut by the power loss",
     ("started_files", "s082/part1/generate.log",
      ["s082/part1/pool.tsv.root", "s082/part1/pool.tsv.qs", "s082/part1/pool.tsv.pv"]),
     ("s082/generate.pid",)),
    ("datagen", "S122: corpus checks", ("file", "s122_corpus_all.pid", "s122_corpus.console"),
     ("s122_corpus_all.pid",)),
    # screens and fits
    ("screen", "S121: screen", ("file", "s121/corpus.txt", "s121_screen_all.console"), ()),
    ("screen", "S123: screen", ("file", "s123/corpus.txt", "s123_screen_all.console"), ()),
    ("screen", "S125: screen", ("file", "s125/corpus.txt", "s125_screen_all.console"),
     ("coord/S125/screen_all.pid",)),
    ("screen", "S136: screen", ("file", "s136/corpus.txt", "s136_screen.console"), ()),
    ("screen", "S136: apply (start at the screen's end, estimated)",
     ("file", "s136_screen.console", "s136_apply.console"), ()),
    ("screen", "S101: screen", ("file", "s101_screen.pid", "s101_screen_all.console"),
     ("s101_screen.pid",)),
    ("screen", "S122: the margin, spread and census runs before the screen",
     ("span", "s122", 1, "2026-11-02T00:00:00", "2026-11-02T12:00:00"), ()),
    ("screen", "S122: screen voided by DEC-349 (two-fold labels)",
     ("span", "s122/screen_void_twofold", 99, None, None), ()),
    ("screen", "S124: screen, kept from `../chesso-s124p2`",
     ("span", "coord/S124/keep/s124p2/screen", 99, None, None),
     ("coord/S124/keep/s124p2/screen/all.pid",)),
    # timing: the families' cost runs that left no pid
    ("timing", "S121: cost", ("started", "s121_cost.console"), ()),
    ("timing", "S121: cost, fifth mask", ("started", "s121_cost5.console"), ()),
    ("timing", "S123: cost, voided after a minute", ("started", "s123_cost_void1.console"), ()),
    ("timing", "S123: cost", ("started", "s123_cost.console"), ()),
    ("timing", "S125: cost", ("started", "s125_cost.console"), ()),
    ("timing", "S125: cost of the candidate", ("started", "s125_cost_cand.console"),
     ("coord/S125/cost_cand.pid",)),
    ("timing", "S122: cost", ("started", "s122_cost.console"), ()),
    ("timing", "S122: cost of the candidate", ("started", "s122_cost_cand.console"), ()),
    # S102's phase 1, two run directories
    ("tooling", "S102: phase 1's coverage, clamp and build runs", ("span", "s102", 99, None, None), ()),
    ("tooling", "S102: phase 1's cost and plants, `../chesso-s102p1`",
     ("span", "wt:chesso-s102p1/s102", 99, None, None), ()),
]
COVERED_PIDS = {"s122/corpus/datagen.pid"}


def files_under(root, depth):
    """Every file under `root` in directories fewer than `depth` levels down; 1 is root's own."""
    root_depth = root.rstrip("/").count("/")
    for here, dirs, files in os.walk(root):
        if here.count("/") - root_depth + 1 >= depth:
            dirs[:] = []
        for name in files:
            path = os.path.join(here, name)
            if not os.path.islink(path):
                yield path


def spans(root, depth, since, until):
    lo = from_local(since) if since else WINDOW[0]
    hi = from_local(until) if until else WINDOW[1]
    times = sorted(t for t in (mtime(p) for p in files_under(root, depth)) if lo <= t <= hi)
    sessions, first = [], None
    for i, t in enumerate(times):
        if first is None:
            first = t
        if i + 1 == len(times) or times[i + 1] - t > GAP:
            sessions.append((first, t))
            first = None
    return sessions


def started_line(path):
    first, _ = head_tail(path)
    m = re.search(r"^\s*started\s+(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:[+-]\d{2}:\d{2})?)", first, re.M)
    return from_local(m.group(1)) if m else None


def total_time(path):
    first, last = head_tail(path)
    m = re.findall(r"Total Time: (\d+):(\d{2}):(\d{2})", first + last)
    if not m:
        return None
    h, mi, s = m[-1]
    return int(h) * 3600 + int(mi) * 60 + int(s)


def newest_inside(directory):
    names = [os.path.join(directory, n) for n in os.listdir(directory)]
    files = [p for p in names if os.path.isfile(p)]
    return max(mtime(p) for p in files) if files else mtime(directory)


def inventory():
    out = []
    for cls, what, spec, _covers in INVENTORY:
        kind = spec[0]
        if kind == "stamp":
            path = t_path(spec[1])
            out.append(run(cls, what, from_stamp(spec[1]), newest_inside(path), "stamp " + spec[1]))
        elif kind == "total":
            path = t_path(spec[1])
            end = mtime(path)
            out.append(run(cls, what, end - total_time(path), end, "total " + spec[1]))
        elif kind == "started":
            path = t_path(spec[1])
            out.append(run(cls, what, started_line(path), mtime(path), "started " + spec[1]))
        elif kind == "started_files":
            out.append(run(cls, what, started_line(t_path(spec[1])),
                           max(mtime(t_path(p)) for p in spec[2]),
                           "started %s, end newest of %s" % (spec[1], ", ".join(spec[2]))))
        elif kind == "file":
            out.append(run(cls, what, mtime(t_path(spec[1])), mtime(t_path(spec[2])),
                           "file %s -> %s" % (spec[1], spec[2]), "estimated" in what))
        elif kind == "span":
            for a, b in spans(t_path(spec[1]), spec[2], spec[3], spec[4]):
                out.append(run(cls, what, a, b, "span " + spec[1]))
        elif kind == "step":
            out.append(run(cls, what, from_local(spec[1]), from_local(spec[2]), "step: " + spec[3],
                           True))
        elif kind == "step_dur":
            end = mtime(t_path(spec[2]))
            out.append(run(cls, what, end - spec[1], end, "step: " + spec[3], True))
        else:
            raise SystemExit("unknown inventory kind %s" % kind)
    return out


# ---------------------------------------------------------------- the pid walk

PID_CLASSES = [
    ("lane", r"spsa"),
    ("reading", r"drift|ltc"),
    ("aa", r"(^|/)aa_"),
    ("rating", r"gauntlet|rating_"),
    ("tooling", r"gate|/gx$|mutation|mutants"),
    ("datagen", r"generate|topup|datagen|corpus|sample|merge|compare|s331_measure"),
    ("timing", r"cost|run_lto|run_both|run_jcc|run_s273|run_pgo|run_s263|floors|/bench"),
    ("screen", r"screen|curve|side|candidate|/fit|apply|/read"),
    ("tooling", r"."),
]


def gate_kind(path):
    """`gate` for a whole tools/gate.sh run, `gate_extra` for a whole tools/gate_extra.sh run, by the
    marker each prints last; None for a stage's own log, which is part of one of those."""
    _, last = head_tail(path)
    if re.search(r"^GATE-EXTRA-(DONE|FAILED)", last, re.M):
        return "gate_extra"
    if re.search(r"^GATE-(DONE|FAILED)", last, re.M):
        return "gate"
    return None


def pid_walk(roots):
    covered = set(COVERED_PIDS)
    for _cls, _what, _spec, covers in INVENTORY:
        covered.update(covers)
    found, no_end, fixtures, gates = [], [], 0, []
    for root in roots:
        for path in files_under(root, 99):
            rel = os.path.relpath(path, root)
            name = os.path.basename(path)
            if re.search(r"gate.*\.(log|txt)$", name) and WINDOW[0] <= mtime(path) <= WINDOW[1]:
                kind = gate_kind(path)
                if kind:
                    gates.append((kind, path))
            if not name.endswith(".pid") or not (WINDOW[0] <= mtime(path) <= WINDOW[1]):
                continue
            base = path[:-len(".pid")]
            parent, stem = os.path.dirname(base), os.path.basename(base)
            if "sprt" in stem or rel in covered:
                continue
            if any(re.match(re.escape(stem) + r"_\d{8}_\d{6}", n) for n in os.listdir(parent)):
                continue
            ends = [mtime(base + e) for e in (".console", ".log", ".out") if os.path.exists(base + e)]
            if not ends:
                if "/smoke/" in "/" + rel:
                    fixtures += 1
                else:
                    no_end.append((rel, mtime(path)))
                continue
            cls = next(c for c, pattern in PID_CLASSES if re.search(pattern, rel.lower()))
            prefix = "" if root == TUNING else "wt:%s/" % os.path.basename(os.path.dirname(root))
            found.append(run(cls, prefix + rel[:-len(".pid")], mtime(path), max(ends), "pid"))
    gates = [(k, g) for k, g in gates if not os.path.exists(os.path.splitext(g)[0] + ".pid")]
    return found, no_end, fixtures, gates


# ---------------------------------------------------------------- the journal

def boots():
    try:
        listing = json.loads(subprocess.check_output(
            ["journalctl", "--list-boots", "-o", "json", "--no-pager"], universal_newlines=True,
            stderr=subprocess.DEVNULL))
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None
    out = []
    for boot in listing:
        last = boot["last_entry"] / 1e6
        if last < WINDOW[0]:
            continue
        entry = json.loads(subprocess.check_output(
            ["journalctl", "-b", boot["boot_id"], "-n", "1", "-o", "json", "--no-pager"],
            universal_newlines=True, stderr=subprocess.DEVNULL).splitlines()[-1])
        start = int(entry["__REALTIME_TIMESTAMP"]) / 1e6 - int(entry["__MONOTONIC_TIMESTAMP"]) / 1e6
        wait = boot_wait(boot["boot_id"])
        skew = boot["first_entry"] / 1e6 - start - wait
        out.append((start + wait, min(last, WINDOW[1]), "%s%s" % (
            "  (clock read %.1f h ahead at boot)" % (skew / 3600.0) if skew > 600 else "",
            "  (%d min at the boot prompt before the root mounted, not counted)" % (wait / 60) if wait
            else "")))
    return sorted(out)


def boot_wait(boot_id):
    """Seconds the kernel sat before its next message, inside its first minute: a passphrase prompt."""
    proc = subprocess.Popen(["journalctl", "-b", boot_id, "-o", "short-monotonic", "--no-pager"],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True)
    prev, wait = None, 0
    for line in proc.stdout:
        m = re.match(r"\[\s*(\d+\.\d+)\]", line)
        if not m:
            continue
        t = float(m.group(1))
        if prev is not None and prev < 60 and t - prev > 120:
            wait = t - prev
            break
        if t > 60:
            break
        prev = t
    proc.kill()
    proc.wait()
    return wait


# ---------------------------------------------------------------- arithmetic on intervals

def union(intervals):
    merged = []
    for a, b in sorted(intervals):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return merged


def midnight(day):
    return from_local(day.strftime("%Y-%m-%dT00:00:00"))


def days():
    day, last = local(WINDOW[0]).date(), local(WINDOW[1]).date()
    while day <= last:
        yield day
        day += dt.timedelta(days=1)


def per_day(intervals):
    """{date: seconds} of the union of `intervals`, cut at local midnights and to the window."""
    out = {}
    for a, b in union(intervals):
        a, b = max(a, WINDOW[0]), min(b, WINDOW[1])
        while a < b:
            day = local(a).date()
            cut = min(b, midnight(day + dt.timedelta(days=1)))
            out[day] = out.get(day, 0) + cut - a
            a = cut
    return out


def overlap(intervals, a, b):
    """Seconds of the union of `intervals` inside [a, b)."""
    return sum(max(0, min(y, b) - max(x, a)) for x, y in union(intervals))


def crosses_reboot(r, boot_list):
    if not boot_list:
        return False
    starts = [b[0] for b in boot_list]
    return bisect.bisect_right(starts, r["start"]) != bisect.bisect_right(starts, r["end"])


# ---------------------------------------------------------------- the report

def main():
    roots = worktree_tunings()
    runs = verdicts() + inventory()
    walked, no_end, fixtures, gates = pid_walk(roots)
    runs += walked
    runs = [r for r in runs if r["end"] > WINDOW[0] and r["start"] < WINDOW[1]]
    runs.sort(key=lambda r: (r["start"], r["cls"]))
    boot_list = boots()

    print("# " + __doc__.splitlines()[0])
    print("# written by `nice -n 19 python3 -I adocs/data/S347_machine_hours.py`, %s, at `%s`"
          % (dt.date.today().isoformat(), git("rev-parse", "--short", "HEAD").strip()))
    print("# window %s to %s, local time; the script's header says how each column is read"
          % (show(WINDOW[0]), show(WINDOW[1])))
    print("# .tuning/ trees read: the main tree's%s" % "".join(
        ", wt:" + os.path.basename(os.path.dirname(r)) for r in roots if r != TUNING))
    print()

    print("== runs: class, start, end, hours, what, how read ('~' estimated) ==")
    for r in runs:
        flag = "~" if r["est"] else " "
        flag += "!" if crosses_reboot(r, boot_list) else ""
        print("%-8s %s  %s  %6.2f %-2s %s  [%s]" % (r["cls"], show(r["start"]), show(r["end"])[11:],
                                                   (r["end"] - r["start"]) / 3600.0, flag, r["what"],
                                                   r["how"]))
    crossing = [r for r in runs if crosses_reboot(r, boot_list)]
    print("runs crossing a reboot ('!'): %d" % len(crossing))
    print()

    by_cls = {c: per_day([(r["start"], r["end"]) for r in runs if r["cls"] == c]) for c in CLASSES}
    busy = per_day([(r["start"], r["end"]) for r in runs])
    busy_play = per_day([(r["start"], r["end"]) for r in runs if r["cls"] != "tooling"])
    up = per_day([(a, b) for a, b, _ in boot_list]) if boot_list else {}

    print("== by class over the window: runs, hours (union), of them estimated ==")
    for c in CLASSES:
        members = [r for r in runs if r["cls"] == c]
        est = sum(r["end"] - r["start"] for r in members if r["est"])
        print("%-8s %3d runs  %8s  %s" % (c, len(members), hm(sum(by_cls[c].values())),
                                          ("~" + hm(est)) if est else ""))
    print("%-8s %3d runs  %8s  (the union of every class; tooling included)"
          % ("busy", len(runs), hm(sum(busy.values()))))
    print("%-8s %3s       %8s  (the union without tooling)" % ("play", "", hm(sum(busy_play.values()))))
    print()

    print("== by day, hours: Linux up, then each class, then busy (union) and busy without tooling ==")
    cols = ("up",) + CLASSES + ("busy", "play")
    print("%-10s " % "day" + " ".join("%7s" % c[:7] for c in cols))
    for day in days():
        cells = [up.get(day, 0)] + [by_cls[c].get(day, 0) for c in CLASSES] \
            + [busy.get(day, 0), busy_play.get(day, 0)]
        print("%-10s " % day.isoformat() + " ".join(
            ("%7.2f" % (s / 3600.0)) if s else "%7s" % "." for s in cells))
    print()

    print("== windows: calendar days, hours, hours a calendar day ==")
    windows = [("2026-10-08", "2026-11-13", "the 37 days from the rewrite to the last game before the dark"),
               ("2026-11-14", "2026-11-30", "the dark days"),
               ("2026-10-08", "2026-11-30", "both, every whole day of the window")]
    for lo, hi, label in windows:
        lo_d, hi_d = dt.date.fromisoformat(lo), dt.date.fromisoformat(hi)
        sel = [d for d in days() if lo_d <= d <= hi_d]
        n = len(sel)

        def total(table):
            return sum(table.get(d, 0) for d in sel) / 3600.0
        print("%s to %s, %d days, %s:" % (lo, hi, n, label))
        print("  verdict %.1f h (%.2f a day); busy %.1f h (%.2f a day); without tooling %.1f h (%.2f a day);"
              % (total(by_cls["verdict"]), total(by_cls["verdict"]) / n, total(busy), total(busy) / n,
                 total(busy_play), total(busy_play) / n))
        if boot_list:
            up_days = sum(1 for d in sel if up.get(d, 0) > 0)
            play_days = sum(1 for d in sel if busy_play.get(d, 0) > 0)
            print("  Linux up %.1f h (%.2f a day) on %d of the %d days; a run on %d of them;"
                  " busy over Linux up %.0f %%"
                  % (total(up), total(up) / n, up_days, n, play_days,
                     100.0 * total(busy) / total(up) if total(up) else 0))
    print()

    print("== nights, 20:00 to 08:00, and days, 08:00 to 20:00, from the rewrite to 2026-11-13 ==")
    verdict_ends = [r["end"] for r in runs if r["cls"] == "verdict" and not r.get("stop")]
    stop_ends = [r["end"] for r in runs if r["cls"] == "verdict" and r.get("stop")]
    all_iv = [(r["start"], r["end"]) for r in runs]
    play_iv = [(r["start"], r["end"]) for r in runs if r["cls"] != "tooling"]
    up_iv = [(a, b) for a, b, _ in boot_list] if boot_list else []
    halves = {"night": [], "day": []}
    print("%-10s %-5s %6s %6s %6s %s" % ("evening of", "half", "up", "busy", "play", "verdicts ended"))
    for day in days():
        if day > dt.date(2026, 11, 13):
            break
        for half, lo, hi in (("day", day.strftime("%Y-%m-%dT08:00:00"), day.strftime("%Y-%m-%dT20:00:00")),
                             ("night", day.strftime("%Y-%m-%dT20:00:00"),
                              (day + dt.timedelta(days=1)).strftime("%Y-%m-%dT08:00:00"))):
            a, b = from_local(lo), from_local(hi)
            cell = [overlap(iv, a, b) / 3600.0 for iv in (up_iv, all_iv, play_iv)]
            ended = sum(1 for t in verdict_ends if a <= t < b)
            stopped = sum(1 for t in stop_ends if a <= t < b)
            halves[half].append(cell + [ended, stopped])
            if half == "night":
                print("%-10s %-5s %6.2f %6.2f %6.2f %d" % (day.isoformat(), half, cell[0], cell[1], cell[2],
                                                          ended))
    for half in ("day", "night"):
        rows = halves[half]
        whole = [r for r in rows if r[0] >= 11.5]
        print("%-5s halves %2d: up %.1f h, busy %.1f h, play %.1f h, verdicts ended %d (segment stops at"
              " shutdown %d, not counted); up the whole 12 h on %d,"
              " and on those busy %.2f h a half on average, play %.2f h, %d verdicts ended"
              % (half, len(rows), sum(r[0] for r in rows), sum(r[1] for r in rows), sum(r[2] for r in rows),
                 sum(r[3] for r in rows), sum(r[4] for r in rows), len(whole),
                 sum(r[1] for r in whole) / len(whole) if whole else 0,
                 sum(r[2] for r in whole) / len(whole) if whole else 0, sum(r[3] for r in whole)))
    print()

    print("== Linux boots in the window (journal; end = last entry, a floor where a boot did not shut down) ==")
    if boot_list is None:
        print("journalctl unreadable here: no boot record")
    else:
        for a, b, note in boot_list:
            print("%s to %s  %6.2f h%s" % (show(a), show(b), (b - a) / 3600.0, note))
    print()

    print("== not counted ==")
    for kind, pattern in (("gate", r"(^|/)gate\d*$|/gate_(?!extra)|/gate$"), ("gate_extra", r"gate_extra|/gx$")):
        durations = sorted(r["end"] - r["start"] for r in walked
                           if r["cls"] == "tooling" and re.search(pattern, r["what"])
                           and not (kind == "gate" and "gate_extra" in r["what"]))
        med = statistics.median(durations) if durations else 0
        count = sum(1 for k, _ in gates if k == kind)
        print("%s runs whose log carries its end marker and no pid file: %d; at the pid-indexed %s runs'"
              " median of %s (%d runs) about %s, kept out of every total above"
              % (kind, count, kind, hm(med), len(durations), hm(med * count)))
    print("pid files with no end file (start only, not counted): %d" % len(no_end))
    for rel, t in no_end:
        print("  %s  %s" % (show(t), rel))
    print("pid files of test fixtures under a smoke/ directory, no end file, not runs: %d" % fixtures)
    print("not recoverable from what survives, so not here at all: runs written in a worktree since"
          " removed whose console was not kept (S118's timing, DEC-332's verdict; S119's tier timings;"
          " S124's cost runs; S259, S277 and S285's re-mining; S268 to S274's timings beyond the"
          " pid-indexed ones);"
          " mutation runs and Tier-2 Debug self-plays with no pid file (coord/S118's, coord/S124's);"
          " builds outside a gate; and anything run by hand in a terminal")


if __name__ == "__main__":
    main()
