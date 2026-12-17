#!/usr/bin/env python3
"""S395's evidence for accept (4): no recorded run of datagen, feature_audit or
margin_census is refused by S395.

Each tool reads and ranges each numeric option alone, in its option loop and
before any file is opened, so a command parses exactly when each of its
(option, value) pairs does (the coordinator's reading, 2026-12-17, as S365's).
This takes every pair from the record and feeds each distinct one alone to its
tool, the output or the corpus in a directory that does not exist: a pair that
parses ends at datagen's `cannot write` or the others' `could not load`.
margin_census is given `--k 1` beside any other option, since without a K it
stops before the load.

A command is a line of adocs/data/*.sh, `\\` continuations joined and comment
lines skipped, that runs one of the three: a word ending in the tool's name
followed by an option (a path, a printed `command   datagen` line or
S126_refit.sh's CORPUS_COMMAND), or a "$variable" at the head of the line
whose assignment in the file names the tool or `census_for`; failing that, by
its options alone: --leaf is datagen's, --also or --loss-margin
margin_census's, --free, --plant or a --no- switch feature_audit's. In the other
files here, a `command   <tool>` line a run printed. Values are read as S365's
script reads them (imported, not copied), with two additions: a bash array
`"${NAME[@]}"` is written out from every literal assignment of NAME in the
file, and a variable is also read from an assignment indented or sharing its
line with others, as S331_measure.sh and S352_compare.sh set them per stage. A
value only a run held is listed as not fed.

    python3 -I -B adocs/data/S395_recorded_values.py build/tools/datagen \\
        build/tools/feature_audit build/tools/margin_census

Its reading is S395_recorded_values.txt. Exit 0 when no pair is refused.
"""
import collections, glob, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import S365_recorded_values as s365  # noqa: E402

NUMERIC = {
    "datagen": "games|nodes|random-plies|max-plies|opening-limit|resign-score|resign-plies|quiet-limit|threads|seed|hash",
    "feature_audit": "plant-k|sample",
    "margin_census": "k|threads|also|loss-margin",
}
PAIRS = {tool: re.compile(r"(?<![\w-])--(%s)\s+(\S+)" % names) for tool, names in NUMERIC.items()}
TOOL = r"(datagen|feature_audit|margin_census)"
NAMED = re.compile(r"(?:^|[\s\"'(/])%s\"?\s+--" % TOOL)
HEAD = re.compile(r"^\s*(?:\(\s*cd\s+\S+\s*&&\s*|exec\s+|nice\s+-n\s+\S+\s+|pin\s+|\w+=\S*\s+)*\"?\$\{?(\w+)\}?\"?\s+--")
SIGNATURE = (("datagen", r"--leaf\s"), ("margin_census", r"--(also|loss-margin)\s"),
             ("feature_audit", r"--(free|plant|no-columns|no-identities|no-occurrence|no-collinearity)\b"))
MISSING = "/nonexistent/S395.tsv"


def tool_of(line, text):
    """The tool a joined line runs, or None."""
    named = NAMED.search(line)
    if named:
        return named.group(1)
    head = HEAD.match(line)
    if not head:
        return None
    for value in re.findall(r"(?:^|[\s;(])(?:local\s+)?%s=(\S+)" % head.group(1), text, re.M):
        found = re.search(TOOL, value)
        if found:
            return found.group(1)
        if "census_for" in value:
            return "margin_census"
    for tool, signature in SIGNATURE:
        if re.search(signature, line + " "):
            return tool
    return None


def commands(path, text):
    """(line number, tool, command line) for each command of the three."""
    if not path.endswith(".sh"):
        return [(n, m.group(1), l) for n, l in enumerate(text.split("\n"), 1)
                for m in [re.match(r"\s*command +%s " % TOOL, l)] if m]
    found, start, joined = [], 1, ""
    for n, line in enumerate(text.split("\n"), 1):
        start = start if joined else n
        joined += line
        if joined.endswith("\\"):
            joined = joined[:-1] + " "
            continue
        if not joined.lstrip().startswith("#"):
            tool = tool_of(arrays(joined, text), text)
            if tool:
                found.append((start, tool, joined))
        joined = ""
    return found


def arrays(line, text):
    """The line with each `${NAME[@]}` or `${NAME[*]}` written out from every
    literal assignment `NAME=(...)` in the file."""
    def body(match):
        name = match.group(1)
        found = re.findall(r"(?:^|[\s;(])(?:local\s+)?%s=\(([^)]*)\)" % name, text, re.M)
        return " ".join(" ".join(b.replace("\\\n", " ").split()) for b in found) if found else match.group(0)
    once = re.sub(r"\"?\$\{(\w+)\[[@*]\]\}\"?", body, line)
    return re.sub(r"\"?\$\{(\w+)\[[@*]\]\}\"?", body, once)


def values(raw, text, depth=0):
    """S365's values(), then any other literal assignment of the variable,
    and one that names another variable, `NAME="${NAME:-$OTHER}"`, read as
    OTHER."""
    found = s365.values(raw, text)
    var = re.fullmatch(r"\"?\$\{?(\w+)(?::-[\w.]*)?\}?\"?", raw)
    if not var:
        return found
    name = var.group(1)
    more = re.findall(r"(?:^|[\s;(])(?:local\s+)?%s=\"?(?:\$\{%s:-)?([\w.+-]+)\}?\"?(?=[\s;)]|$)"
                      % (name, name), text, re.M)
    if depth < 2:
        for other in re.findall(r"(?:^|[\s;(])(?:local\s+)?%s=\"?(?:\$\{%s:-)?\$\{?(\w+)\}?\}?\"?(?=[\s;)]|$)"
                                % (name, name), text, re.M):
            if other != name:
                more += [v for v in values("$" + other, text, depth + 1) if v is not None]
    known = [v for v in found if v is not None]
    merged = known + [v for v in more if v not in known]
    return merged or found


def main():
    binaries = dict(zip(("datagen", "feature_audit", "margin_census"), sys.argv[1:4]))
    fed, not_fed = collections.defaultdict(list), []
    for path in sorted(glob.glob(os.path.join(s365.ROOT, "adocs", "data", "*"))):
        try:
            text = open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        for number, tool, line in commands(path, text):
            where = "%s:%d" % (os.path.basename(path), number)
            for option, raw in PAIRS[tool].findall(arrays(s365.spliced(line, text), text)):
                for value in values(raw, text):
                    if value is None:
                        not_fed.append("%s %s --%s %s" % (where, tool, option, raw))
                    else:
                        fed[(tool, option, value)].append(where)
    refused = 0
    for (tool, option, value), sites in sorted(fed.items()):
        context = ["--out" if tool == "datagen" else "--data", MISSING]
        if tool == "margin_census" and option != "k":
            context += ["--k", "1"]
        run = subprocess.run([binaries[tool]] + context + ["--" + option, value],
                             capture_output=True, text=True, timeout=60)
        want = ("cannot write %s" % MISSING if tool == "datagen"
                else "could not load %s: cannot read %s" % (MISSING, MISSING))
        ok = run.returncode == 1 and (run.stdout + run.stderr).strip() == want
        refused += not ok
        print("%s %s --%s %s  %d sites, first %s%s" % ("ok     " if ok else "REFUSED", tool, option, value,
                                                     len(sites), sites[0], "" if ok else ": " + run.stderr.strip()))
    print("\n".join("not fed, a run's own value: " + line for line in not_fed))
    print("S395 recorded values: %d pairs fed, %d refused, %d not fed" % (len(fed), refused, len(not_fed)))
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
