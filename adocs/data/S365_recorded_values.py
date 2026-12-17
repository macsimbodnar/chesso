#!/usr/bin/env python3
"""S365's evidence for accept (3): no recorded tuner command is refused by S365.

The tuner reads and ranges each numeric option alone, in its option loop and
before any file is opened, so a command parses exactly when each of its
(option, value) pairs does. This takes every pair from the record, the tuner
commands in adocs/data/*.sh and every `command   tuner` line a run printed,
and feeds each distinct pair alone, with --data in a directory that does not
exist: a pair that parses ends at `could not hash`. A command is a line, `\\`
continuations joined, whose first word names the tuner, or is a "$variable"
binary given --epochs, --holdout or --only. A `$NAME` is read from the
file's own `NAME=...` (several words, as `$common` and `$FIT` hold, a
variable inside them read in turn), its `${NAME:-d}`
default, or each word of a `for NAME in` list, and `$(f N)` from a function
that is one `echo`. A value only a run held -- K read from a probe's file, a
function's argument -- is listed as not fed.

    python3 -I -B adocs/data/S365_recorded_values.py build/tools/tuner build-tune/tools/tuner

`--margin` goes to the tune build, which alone takes it. Its reading is
S365_recorded_values.txt. Exit 0 when no pair is refused.
"""
import collections, glob, os, re, subprocess, sys

PAIR = re.compile(r"(?<![\w-])--(epochs|report|patience|threads|seed|validation|lambda|k|lr|margin)\s+(\S+)")
PREFIX = re.compile(r"^\s*(?:\w+=\S*\s+|nice\s+-n\s+\S+\s+|taskset\s+-c\s+\S+\s+|pin\s+)*")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def commands(path, text):
    """(line number, command line) for each tuner command in the file."""
    if not path.endswith(".sh"):
        return [(n, l) for n, l in enumerate(text.split("\n"), 1) if re.match(r"command +tuner ", l)]
    found, start, joined = [], 1, ""
    for n, line in enumerate(text.split("\n"), 1):
        start = start if joined else n
        joined += line
        if joined.endswith("\\"):
            joined = joined[:-1] + " "
            continue
        first = (PREFIX.sub("", joined).split() or [""])[0]
        if "=" not in first and (re.search(r"[$/]\S*tuner\"?$", first) or (
                first.startswith(('"$', "$")) and re.search(r"\s--(epochs|holdout|only)\s", joined + " "))):
            found.append((start, joined))
        joined = ""
    return found


def spliced(line, text):
    """The line with a file-level variable of several words, or a one-echo
    function's call, written out."""
    for name, value in re.findall(r"^(\w+)=\"([^\"]*\s[^\"]*)\"", text, re.M):
        line = re.sub(r"\$\{?%s\}?(?!\w)" % name, " ".join(value.split()), line)
    for name, body in re.findall(r"^(\w+)\(\)\s*\{\s*\n\s*echo \"([^\"]*)\"\s*\n\}", text, re.M):
        line = re.sub(r"\$\(%s(?: ([^)]*))?\)" % name,
                      lambda m: body.replace("$1", (m.group(1) or "").strip("\"'")), line)
    return line


def values(raw, text):
    """What a word gave the option: itself, or its variable's values; None
    for a value only the run held."""
    var = re.fullmatch(r"\"?\$\{?(\w+)(?::-([\w.]*))?\}?\"?", raw)
    if not var:
        return [None] if "$" in raw else [raw.strip("\"'")]
    name, default = var.groups()
    loop = re.search(r"\bfor %s in ([\w. +-]+?);" % name, text)
    top = re.search(r"^%s=\"?(?:\$\{%s:-)?([\w.+-]+)\}?\"?\s*(?:#.*)?$" % (name, name), text, re.M)
    return loop.group(1).split() if loop else [top.group(1) if top else default]


def main():
    tuner, tune_tuner = sys.argv[1:3]
    fed, not_fed = collections.defaultdict(list), []
    for path in sorted(glob.glob(os.path.join(ROOT, "adocs", "data", "*"))):
        try:
            text = open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in commands(path, text):
            where = "%s:%d" % (os.path.basename(path), number)
            for option, raw in PAIR.findall(spliced(line, text)):
                for value in values(raw, text):
                    if value is None:
                        not_fed.append("%s --%s %s" % (where, option, raw))
                    else:
                        fed[(option, value)].append(where)
    refused = 0
    for (option, value), sites in sorted(fed.items()):
        run = subprocess.run([tune_tuner if option == "margin" else tuner, "--data", "/nonexistent/S365.tsv",
                              "--only", "material", "--" + option, value], capture_output=True, text=True, timeout=60)
        ok = run.returncode == 1 and run.stderr.strip() == "could not hash /nonexistent/S365.tsv"
        refused += not ok
        print("%s --%s %s  %d sites, first %s%s" % ("ok     " if ok else "REFUSED", option, value, len(sites), sites[0],
                                                   "" if ok else ": " + run.stderr.strip()))
    print("\n".join("not fed, a run's own value: " + line for line in not_fed))
    print("S365 recorded values: %d pairs fed, %d refused, %d not fed" % (len(fed), refused, len(not_fed)))
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
