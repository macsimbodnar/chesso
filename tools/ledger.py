#!/usr/bin/env python3
"""The SPRT ledger, regenerated from `git log` and the pre-DEC-220 seed.

    python3 tools/ledger.py              # the table and the figures paragraph
    python3 tools/ledger.py --table      # the table alone
    python3 tools/ledger.py --figures    # the figures paragraph alone
    python3 tools/ledger.py --no-git     # the seed rows alone, no git call
    python3 tools/ledger.py --audit-seed-class   # the seed's class column
                                                 # against the rule below
    python3 tools/ledger.py --stamp      # the stamp plan.md's standing and
                                         # cost sections carry (S359)
    python3 tools/ledger.py --rev <commit> [any of the above]
                                         # the ledger as at that commit
    python3 tools/ledger.py --pending <message file> [any of the above]
                                         # the ledger the commit about to be
                                         # made leaves (S359)

That first command is what regenerates `adocs/plan.md`'s "What this costs"
ledger: its output replaces the table under "### The ledger" and the figures
paragraph after it, whole, at every verdict (DEC-136, DEC-220). Nothing in
that section is typed by hand any more -- the eight "With X the ledger holds
N" paragraphs it replaces were re-typed at every verdict and are the class of
number the 2026-09-04 plan review found stale (its F03).

AT A REVISION, S359. `--rev <commit>` reads `git log` from that commit and
both files, the seed and the override file, out of its tree, so it prints
the ledger as it stood there whatever the working tree and HEAD hold; at a
clean HEAD it prints byte for byte what the plain run prints. `tools/gate.sh`
reads the ledger at the parent of the commit it judges, which is HEAD in
`--message` mode and `<ref>^` by ref, and holds plan.md to it. A commit whose
tree lacks a file the run reads is refused by name, as the plain run refuses a
missing file (`--no-git` reads the seed alone), so it reads back to S334's
commit, which added the override file.

THE PENDING COMMIT, S359. `--pending <message file>` prints the ledger the
commit about to be made leaves: `git log` from HEAD, both files as staged in
the index (git's `:<path>`, which a refusal names), and the row the message's
own block adds, read as `git commit -F` records the message -- trailing blanks
dropped, the subject the first paragraph joined by spaces, as git's `%s`
gives it. A message with no `SPRT |` line adds no row, and a staged seed or
override change is read all the same. Nothing is written into the
repository. `tools/gate.sh --message` asks it before the suite, as it asks
`--rev <ref>` by ref, so an input no later ledger could print -- an override
row that corrects nothing, a block whose subject names no step -- is refused
in the commit that brings it, rather than in every commit after it, the one
that would remove it among them (S359's fast check, F1). The pending row has
no sha until the commit is made, so no override can name it and `--stamp`
over it is refused. A message whose block comes under a first paragraph
holding a line led by `#` is refused: `git commit -F` keeps that line, under
git's default cleanup for `-F`, and `commit.cleanup=strip`, `--cleanup=strip`
or `-e` drop it, so the subject, and the run id read from it, would depend
on how the commit is made (S359's second fast check, G2).

`--stamp` prints "from the ledger at <n> rows, the last <run> (`<sha>`)":
the row count, the last row's run, and the first seven hex digits of the
commit that closed it -- the stamp "Where chesso stands" and "What this
costs" carry, which the gate holds to the ledger at the parent. A seed row
was closed in no commit, so a ledger whose last row is the seed's has no
stamp and is refused.

WHERE THE ROWS COME FROM. Two sources, in this order:

  1. `adocs/data/ledger_seed.tsv`, the twenty verdicts taken before DEC-220,
     copied once from the table they are printed back into and never
     rewritten, and S055's H0, taken after it from a working tree whose log
     no block can name (S256). Its own header says so.
  2. Every commit in `git log` whose message carries DEC-220's result block,
     oldest first. A commit that closes an SPRT verdict -- H1, H0 or no
     verdict -- carries six lines after its body and before `Bench:`:

         SPRT | cand <sha>[+<hex>] vs ref <sha>, <tc>, Hash=<n>, <book>, {e0, e1} nElo
         Elo | <x> +/- <y>, nElo <x> +/- <y>
         LLR | <l> (<a>, <b>) -> H1|H0|none
         Games | N: <n> W: <w> L: <l> D: <d>, Ptnml [<5>]
         Wall | <h> h <m> m, <g> games/h, forfeits <f>
         Log | adocs/data/<file>

     `tools/gate.sh` refuses a commit whose block is missing a line, malformed
     or disagrees with the `Results of cand-<sha> vs ref-<sha>` line of the log
     it names, so a block that reaches `git log` has already been checked
     against its own evidence. This script checks the shape again anyway and
     dies loudly on the first bad one: a ledger that silently drops a verdict
     is worse than one that refuses to print. `+<hex>` marks a candidate
     played from a dirty working tree (S256): HEAD plus the diff whose blob id
     starts with <hex>, and that diff must be in the commit's tree under
     adocs/data/ -- checked here too, since the gate checked a tree and this
     reads a commit.

THE RUN ID AND THE DESCRIPTION are not in the block -- it carries shas, not
step ids -- so they are read from the commit subject, by this rule:

  run    the first `S<nnn>` in the subject, plus any run qualifiers that
         follow it immediately (` v<n>`, ` leg <n>`, ` F<nn>`), so
         "Record S098 v3 leg 1's H0 for ..." gives "S098 v3 leg 1". A subject
         with no `S<nnn>` is an error naming the sha.
  what   the subject with, in order, a leading "Record ", the run phrase, a
         possessive "'s", a leading verdict word ("H1", "H0", "no verdict",
         "verdict") with its punctuation and a leading "for " removed, then
         trimmed of surrounding punctuation. Nothing left means the whole
         subject is used.

So the subject a verdict-closing commit wants is "Record S231's H1 for the
null child's two-ply key" or "Record S231's verdict: the null child's two-ply
key" -- either reads out as run "S231", what "the null child's two-ply key".

WHEN A SUBJECT BREAKS THE RULE. History is never rewritten, so a closing
commit subjected outside that form keeps a garbled row at every regeneration
-- 1ffc96e's "Ship S122's fitted king safety family on its H1 (S122, DEC-353)"
read "Ship 's fitted king safety family on its H1 (S122, DEC-353)". Its
correction is a row of `tools/ledger_overrides.tsv`, keyed by the commit's
full sha. It replaces the description, and the run too when the row carries
a fourth cell, `run`, under a header naming it (S337): 775dafd's "Record S022
verdict 1's H0: ..." read run "S022", since "verdict 1" is no qualifier the
rule reads. A row without that cell keeps the run the subject gives; the
numbers and the class come from the block either way. Not read under
`--no-git`, which reads no commit. Each of these refuses to print, so a
correction cannot outlive its reason or pile up unseen:

  - a key that is not 40 lowercase hex -- an abbreviation is unique only in
    the history it was taken from -- or a key listed twice;
  - a `what` that is empty or carries `|`, a `by` that names no step or
    decision (S<nnn>, DEC-<nnn>), or a `run` that is not a run id the rule
    could read from a subject (the whole cell matched by RUN_RE), or names
    another step than the subject's -- it qualifies the step, so a typo
    cannot move a verdict to another step's row;
  - a sha that closes no verdict the ledger prints: no block, or a later
    carrier of a verdict an earlier commit closed;
  - a sha whose subject already reads out cleanly: "Record <run>'s <verdict
    word>" and " for ", ": " or ", " around exactly what the rule reads from
    it, which the rule reads back from every such variant -- the parser's
    own answer, so a subject it garbles inside the form can still be
    corrected. S334;
  - a row that changes nothing: its run, or the subject's when it has none,
    and its `what` are both what the rule already reads. S337.

THE CLASS RULE decides what a future verdict is expected to cost, which is the
only thing the split is for. plan.md states it as: an effect outside the
bounds interval is fast class; inside it, on a bound, or a true zero is slow.
An effect is known only through its interval, and "on a bound" and "a true
zero" are statements about the truth, so the coded rule compares intervals:

    fast   the nElo estimate's interval [x - y, x + y] is disjoint from the
           bounds pair [elo0, elo1]
    slow   the two overlap -- the truth may be inside the pair or on a bound

Both ends are nElo: the bounds pair is nElo under `model=normalized`, so the
`Elo |` line's nElo estimate is the one compared, never its Elo estimate. A
seed row's class is the seed's, not this rule's; the seed's header records the
two rows where they differ and `--audit-seed-class` prints the comparison.

CONVENTIONS. A duration prints truncated to the whole minute, which is how
plan.md's mean and median were written by hand; hours print to two decimals
and games an hour to one. Stdlib only, no build, no engine, runs in under a
second.
"""

import io
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED_PATH = "adocs/data/ledger_seed.tsv"
OVERRIDES_PATH = "tools/ledger_overrides.tsv"
SEED = os.path.join(REPO, *SEED_PATH.split("/"))
OVERRIDES = os.path.join(REPO, *OVERRIDES_PATH.split("/"))
# The first seven hex digits of the commit a stamp names: every stamp plan.md
# has carried is seven, and a fixed width keeps the stamp one string on every
# clone, where `%h` widens with the object count.
STAMP_SHA = 7

COLUMNS = ("run", "what", "wall", "games", "bounds", "verdict", "elo", "nelo",
           "class", "source")
# `run` is optional, as a column and in each row under it. S337.
OVERRIDE_COLUMNS = ("sha", "what", "by", "run")
OVERRIDE_REQUIRED = 3

# The six lines of DEC-220's block, one tight pattern each. Anchored, because a
# line that nearly matches is the failure this is written to catch.
BLOCK_RE = {
    "SPRT": re.compile(
        r"^SPRT \| cand (?P<cand>[0-9a-f]{7,40}(?:\+(?P<diff>[0-9a-f]{7,40}))?) "
        r"vs ref (?P<ref>[0-9a-f]{7,40}), "
        r"(?P<tc>[^,]+), Hash=(?P<hash>\d+), (?P<book>[^,]+), "
        r"\{(?P<elo0>-?\d+(?:\.\d+)?), (?P<elo1>-?\d+(?:\.\d+)?)\} nElo$"),
    "Elo": re.compile(
        r"^Elo \| (?P<elo>[-+]?\d+(?:\.\d+)?) \+/- (?P<elo_err>\d+(?:\.\d+)?), "
        r"nElo (?P<nelo>[-+]?\d+(?:\.\d+)?) \+/- (?P<nelo_err>\d+(?:\.\d+)?)$"),
    "LLR": re.compile(
        r"^LLR \| (?P<llr>[-+]?\d+(?:\.\d+)?) "
        r"\((?P<a>[-+]?\d+(?:\.\d+)?), (?P<b>[-+]?\d+(?:\.\d+)?)\) "
        r"-> (?P<outcome>H1|H0|none)$"),
    "Games": re.compile(
        r"^Games \| N: (?P<n>\d+) W: (?P<w>\d+) L: (?P<l>\d+) D: (?P<d>\d+), "
        r"Ptnml \[(?P<ptnml>\d+, \d+, \d+, \d+, \d+)\]$"),
    "Wall": re.compile(
        r"^Wall \| (?P<h>\d+) h (?P<m>\d+) m, (?P<rate>\d+(?:\.\d+)?) games/h, "
        r"forfeits (?P<forfeits>\d+)$"),
    "Log": re.compile(r"^Log \| (?P<path>adocs/data/[A-Za-z0-9._/-]+)$"),
}

RUN_RE = re.compile(r"\bS\d{3}((?: v\d+| leg \d+| F\d+)*)")
# The form the subject rule is written for: "Record <run>'s", a verdict word,
# a separator and the description. Only a subject outside it, or one the rule
# still garbles inside it, may take an override; see subject_reads_cleanly.
VERDICT_WORDS = ("H1", "H0", "no verdict", "verdict")
SUBJECT_SEPARATORS = (" for ", ": ", ", ")
NUMBER_WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve "
    "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty "
    "twenty-one twenty-two twenty-three twenty-four twenty-five twenty-six "
    "twenty-seven twenty-eight twenty-nine thirty").split()


class LedgerError(Exception):
    """A row that cannot be parsed. Loud by design: never a dropped verdict."""


def die(message):
    sys.stderr.write("ledger.py: %s\n" % message)
    sys.exit(2)


def wall_seconds(text):
    """Seconds from a `<h> h <m> m <s> s` wall string, any part absent."""
    total = 0
    for value, unit in re.findall(r"(\d+)\s*([hms])\b", text):
        total += int(value) * {"h": 3600, "m": 60, "s": 1}[unit]
    if total == 0:
        raise LedgerError("wall time [%s] parses to nothing" % text)
    return total


def hm(seconds):
    """Truncated to the whole minute: plan.md's own convention for these."""
    seconds = int(seconds)
    return "%d h %02d m" % (seconds // 3600, seconds % 3600 // 60)


def parse_bounds(text):
    match = re.match(r"^\{(-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?)\}$", text.strip("`"))
    if not match:
        raise LedgerError("bounds [%s] are not in `{elo0, elo1}` form" % text)
    return float(match.group(1)), float(match.group(2))


def classify(nelo, nelo_err, elo0, elo1):
    """fast when the nElo interval misses the bounds pair, slow when it does not."""
    low, high = nelo - nelo_err, nelo + nelo_err
    return "fast" if (high < elo0 or low > elo1) else "slow"


def parse_nelo(text):
    match = re.match(r"^([-+]?\d+(?:\.\d+)?) \+/- (\d+(?:\.\d+)?)$", text.strip())
    if not match:
        raise LedgerError("nElo [%s] is not in `<x> +/- <y>` form" % text)
    return float(match.group(1)), float(match.group(2))


def read_seed(path):
    with open(path) as handle:
        return parse_seed(handle, path, os.path.relpath(path, REPO))


def parse_seed(lines, where, origin):
    """The seed's rows from its lines: a file's, or a commit's blob under
    `--rev`. `where` names the file in a refusal, `origin` in each row."""
    rows = []
    header = None
    for number, line in enumerate(lines, 1):
        if line.startswith("#") or not line.strip():
            continue
        cells = line.rstrip("\n").split("\t")
        if header is None:
            header = cells
            if tuple(header) != COLUMNS:
                die("%s:%d: header is %s, expected %s"
                    % (where, number, header, list(COLUMNS)))
            continue
        if len(cells) != len(COLUMNS):
            die("%s:%d: %d columns, expected %d"
                % (where, number, len(cells), len(COLUMNS)))
        row = dict(zip(COLUMNS, cells))
        try:
            row["seconds"] = wall_seconds(row["wall"])
            row["games_n"] = int(row["games"])
            parse_bounds(row["bounds"])
            parse_nelo(row["nelo"])
        except (LedgerError, ValueError) as error:
            die("%s:%d: %s" % (where, number, error))
        if row["class"] not in ("fast", "slow"):
            die("%s:%d: class is [%s], expected fast or slow"
                % (where, number, row["class"]))
        row["origin"] = "%s:%d" % (origin, number)
        rows.append(row)
    if header is None:
        die("%s: no header row" % where)
    return rows


def split_run_and_what(subject):
    """The run id and the description, from the commit subject. See the header."""
    match = RUN_RE.search(subject)
    if not match:
        raise LedgerError("subject [%s] carries no S<nnn> run id; a commit "
                          "closing a verdict names its step in the subject"
                          % subject)
    run = match.group(0)
    what = subject[:match.start()] + subject[match.end():]
    what = re.sub(r"^Record\s+", "", what.strip())
    what = re.sub(r"^'s\b", "", what).strip()
    what = re.sub(r"^(?:no verdict|verdict|H1|H0)\b[:,]?\s*", "", what)
    what = re.sub(r"^(?:no verdict|verdict)\b[:,]?\s*", "", what)
    what = re.sub(r"^for\s+", "", what)
    what = what.strip(" \t:,;-")
    return run, what or subject.strip()


def subject_reads_cleanly(subject):
    """True when the subject is the rule's form wrapped around exactly the
    description the rule reads from it, and the rule reads that description
    back from every variant of the form. Asked of the parser itself, so the
    two cannot disagree: "Record S231's H1: verdict stands" reads "stands" and
    is not clean, nor is "Record S231's H1 for for x", whose "for x" another
    variant would read as "x"."""
    run, what = split_run_and_what(subject)
    forms = ["Record %s's %s%s%s" % (run, word, separator, what)
             for word in VERDICT_WORDS for separator in SUBJECT_SEPARATORS]
    return subject in forms and all(
        split_run_and_what(form) == (run, what) for form in forms)


def read_overrides(path):
    """{full sha: {"what", "by", "run", "origin"}} from the override file, or
    a LedgerError naming the line; "run" is None where the row has no `run`
    cell. S334, S337; WHEN A SUBJECT BREAKS THE RULE above says why each
    refusal is there."""
    try:
        handle = open(path)
    except OSError as error:
        raise LedgerError("the override file cannot be read: %s" % error)
    with handle:
        return parse_overrides(handle, os.path.relpath(path, REPO))


def parse_overrides(lines, label):
    """`read_overrides`'s reading of the file's lines: a file's, or a
    commit's blob under `--rev`. `label` names the file in a refusal."""
    overrides = {}
    header = None
    for number, line in enumerate(lines, 1):
        if line.startswith("#") or not line.strip():
            continue
        where = "%s:%d" % (label, number)
        cells = line.rstrip("\n").split("\t")
        if header is None:
            header = cells
            if tuple(header) not in (OVERRIDE_COLUMNS[:OVERRIDE_REQUIRED],
                                     OVERRIDE_COLUMNS):
                raise LedgerError(
                    "%s: header is %s, expected %s, or %s with the "
                    "optional run column"
                    % (where, header,
                       list(OVERRIDE_COLUMNS[:OVERRIDE_REQUIRED]),
                       list(OVERRIDE_COLUMNS)))
            continue
        if not OVERRIDE_REQUIRED <= len(cells) <= len(header):
            raise LedgerError(
                "%s: %d columns, expected %s" % (
                    where, len(cells),
                    OVERRIDE_REQUIRED if len(header) == OVERRIDE_REQUIRED
                    else "%d or %d" % (OVERRIDE_REQUIRED, len(header))))
        sha, what, by = cells[:OVERRIDE_REQUIRED]
        run = (cells[OVERRIDE_REQUIRED] if len(cells) > OVERRIDE_REQUIRED
               else None)
        if not re.match(r"^[0-9a-f]{40}$", sha):
            raise LedgerError(
                "%s: [%s] is not a full sha; the key is the 40-hex sha "
                "`git log --format=%%H` prints, since an abbreviation is "
                "unique only in the history it was taken from"
                % (where, sha))
        if sha in overrides:
            raise LedgerError("%s: %s is listed twice, first at %s; one "
                              "commit takes one description"
                              % (where, sha, overrides[sha]["origin"]))
        if not what.strip() or "|" in what:
            raise LedgerError("%s: `what` is [%s]; it is a table cell, "
                              "so it is not empty and carries no `|`"
                              % (where, what))
        if not re.match(r"^(?:S\d{3}|DEC-\d{3})$", by):
            raise LedgerError("%s: `by` is [%s], expected the step or "
                              "decision that recorded the row, S<nnn> or "
                              "DEC-<nnn>" % (where, by))
        if run is not None and not RUN_RE.fullmatch(run):
            raise LedgerError(
                "%s: `run` is [%s], not a run id the subject rule reads: "
                "S<nnn> and any ` v<n>`, ` leg <n>` or ` F<nn>` after it; "
                "leave the cell out to keep the subject's" % (where, run))
        overrides[sha] = {"what": what, "by": by, "run": run,
                          "origin": where}
    if header is None:
        raise LedgerError("%s: no header row" % label)
    return overrides


def apply_overrides(rows, overrides):
    """The rows with each overridden commit's description, and its run where
    the override names one, replaced, or a LedgerError for an override that
    corrects nothing. S334, S337."""
    by_commit = {row.get("commit"): row for row in rows}
    replaced = {}
    for sha, override in overrides.items():
        row = by_commit.get(sha)
        if row is None:
            raise LedgerError(
                "%s: %s closes no verdict the ledger prints -- no commit of "
                "that sha carries a result block, or it carries again a "
                "verdict an earlier commit closed -- so its override corrects "
                "nothing; drop the row" % (override["origin"], sha))
        if subject_reads_cleanly(row["subject"]):
            raise LedgerError(
                "%s: commit %s's subject [%s] already reads out under the "
                "rule, as [%s]; an override corrects only a subject outside "
                "the rule's form, so drop the row"
                % (override["origin"], sha, row["subject"], row["what"]))
        run = override.get("run") or row["run"]
        if run.split()[0] != row["run"].split()[0]:
            raise LedgerError(
                "%s: commit %s's override names run [%s], another step than "
                "the subject's %s; a `run` cell qualifies the subject's step, "
                "never replaces it"
                % (override["origin"], sha, run, row["run"].split()[0]))
        if (run, override["what"]) == (row["run"], row["what"]):
            raise LedgerError(
                "%s: commit %s's override changes nothing: run [%s] and "
                "description [%s] are what the rule already reads from [%s], "
                "so drop the row"
                % (override["origin"], sha, run, override["what"],
                   row["subject"]))
        replaced[sha] = dict(row, run=run, what=override["what"])
    return [replaced.get(row.get("commit"), row) for row in rows]


def parse_block(sha, subject, body):
    """One commit's six lines into a row, or a LedgerError naming what is wrong."""
    found = {}
    for line in body.split("\n"):
        name = line.split(" |", 1)[0]
        if name not in BLOCK_RE or " |" not in line:
            continue
        match = BLOCK_RE[name].match(line.rstrip())
        if not match:
            raise LedgerError("%s: the `%s |` line does not parse:\n    %s"
                              % (sha, name, line.rstrip()))
        if name in found:
            raise LedgerError("%s: two `%s |` lines; exactly one is allowed"
                              % (sha, name))
        found[name] = match
    missing = [name for name in ("SPRT", "Elo", "LLR", "Games", "Wall", "Log")
               if name not in found]
    if missing:
        raise LedgerError("%s: the result block is missing %s"
                          % (sha, ", ".join("`%s |`" % name for name in missing)))

    sprt, elo, llr, games, wall = (found["SPRT"], found["Elo"], found["LLR"],
                                   found["Games"], found["Wall"])
    elo0, elo1 = float(sprt.group("elo0")), float(sprt.group("elo1"))
    nelo = float(elo.group("nelo"))
    nelo_err = float(elo.group("nelo_err"))
    outcome = llr.group("outcome")
    estimate = "%+.2f +/- %s" % (float(elo.group("elo")), elo.group("elo_err"))
    run, what = split_run_and_what(subject)

    return {
        "run": run,
        "what": what,
        "wall": "%s h %s m" % (wall.group("h"), wall.group("m")),
        "games": games.group("n"),
        "bounds": "{%s, %s}" % (sprt.group("elo0"), sprt.group("elo1")),
        "verdict": ("**no verdict**" if outcome == "none"
                    else "%s, %s" % (outcome, estimate)),
        "elo": estimate,
        "nelo": "%s +/- %s" % (elo.group("nelo"), elo.group("nelo_err")),
        "class": classify(nelo, nelo_err, elo0, elo1),
        "source": found["Log"].group("path"),
        "seconds": int(wall.group("h")) * 3600 + int(wall.group("m")) * 60,
        "games_n": int(games.group("n")),
        "origin": "commit %s" % sha,
        "subject": subject,
        "verdict_key": (sprt.group("cand"), sprt.group("ref"),
                        found["Log"].group("path")),
        "diff_blob": sprt.group("diff"),
    }


def diff_in_commit(sha, diff_blob, repo=REPO):
    """The path under adocs/data/ in `sha`'s tree whose blob id starts with
    `diff_blob`, or a LedgerError. A working-tree candidate's diff (S256)."""
    try:
        listing = subprocess.check_output(
            ["git", "-C", repo, "ls-tree", "-r", sha, "--", "adocs/data"],
            universal_newlines=True)
    except (subprocess.CalledProcessError, OSError) as error:
        raise LedgerError("%s: git ls-tree failed: %s" % (sha, error))
    for line in listing.splitlines():
        meta, _, path = line.partition("\t")
        if meta.split()[2].startswith(diff_blob):
            return path
    raise LedgerError("%s: the candidate was played from a working tree and "
                      "no file under adocs/data/ in that commit has the blob "
                      "id %s, so nothing in the repository rebuilds it"
                      % (sha, diff_blob))


def same_verdict(key, other):
    """Two verdict keys name one verdict: one log, one diff, and each side's
    sha the other's or a prefix of it. `--short` printed eight digits here
    from 2026-12-10 and seven before, so a block carried again may spell a
    side either way (S451)."""
    (cand, ref, log), (cand2, ref2, log2) = key, other
    sha, _, diff = cand.partition("+")
    sha2, _, diff2 = cand2.partition("+")
    return (log == log2 and diff == diff2
            and (sha.startswith(sha2) or sha2.startswith(sha))
            and (ref.startswith(ref2) or ref2.startswith(ref)))


def drop_repeated_verdicts(rows):
    """One row per verdict. A removal that closes a verdict may carry the
    record commit's block again (S235's db1b6fa did), and history is never
    rewritten, so the first commit to carry a pair and log is the row."""
    seen, kept = [], []
    for row in rows:
        key = row.get("verdict_key")
        if key is not None:
            if any(same_verdict(key, earlier) for earlier in seen):
                continue
            seen.append(key)
        kept.append(row)
    return kept


def read_commits(repo=REPO, overrides_path=OVERRIDES, rev=None,
                 overrides=None, pending=None):
    """Every commit carrying an `SPRT |` line, oldest first, with the
    override file's descriptions applied: `git log` from HEAD, or from `rev`
    under `--rev`, and the overrides read from `overrides_path` unless they
    are given already read, as `--rev` reads them out of the commit.
    `pending`, under `--pending`, is the row the commit about to be made adds,
    last, so a verdict it carries again is dropped as any later carrier is."""
    separator = "\x1e"
    command = ["git", "-C", repo, "log", "--reverse",
               "--format=%s" % (separator + "%H%n%h%n%s%n%B")]
    if rev is not None:
        command += [rev, "--"]
    try:
        log = subprocess.check_output(command, universal_newlines=True)
    except (subprocess.CalledProcessError, OSError) as error:
        die("git log failed: %s" % error)

    rows = []
    for chunk in log.split(separator):
        if not chunk.strip():
            continue
        full, sha, subject, body = (chunk.lstrip("\n").split("\n", 3)
                                    + ["", "", ""])[:4]
        if not re.search(r"^SPRT \|", body, re.M):
            continue
        try:
            row = parse_block(sha, subject, body)
            if row["diff_blob"]:
                diff_in_commit(sha, row["diff_blob"], repo)
            row["commit"] = full
            rows.append(row)
        except LedgerError as error:
            die(str(error))
    if pending is not None:
        rows.append(pending)
    try:
        if overrides is None:
            overrides = read_overrides(overrides_path)
        return apply_overrides(drop_repeated_verdicts(rows), overrides)
    except LedgerError as error:
        die(str(error))


def resolve_commit(rev, repo=REPO):
    """The full sha of the commit `rev` names, or a refusal: `--rev` reads a
    commit's history and tree, so a tree, a blob or nothing is no answer."""
    try:
        return subprocess.check_output(
            ["git", "-C", repo, "rev-parse", "--verify", "-q",
             "%s^{commit}" % rev],
            universal_newlines=True, stderr=subprocess.DEVNULL).strip()
    except (subprocess.CalledProcessError, OSError):
        die("--rev [%s] names no commit in this repository" % rev)


def commit_file(sha, path, repo=REPO):
    """The text of `path` in commit `sha`'s tree, or a refusal naming both:
    the plain run refuses a missing file, and so does `--rev`."""
    try:
        return subprocess.check_output(
            ["git", "-C", repo, "cat-file", "blob", "%s:%s" % (sha, path)],
            universal_newlines=True, stderr=subprocess.DEVNULL)
    except (subprocess.CalledProcessError, OSError):
        die("--rev %s: the commit's tree holds no %s, which the ledger at a "
            "revision reads from there" % (sha[:STAMP_SHA], path))


def read_at(sha, git_rows):
    """`--rev`'s sources: the seed out of commit `sha`'s tree and, unless
    `git_rows` is false, `git log` from it with the override file out of the
    same tree."""
    label = "%s:%s" % (sha[:STAMP_SHA], SEED_PATH)
    rows = parse_seed(io.StringIO(commit_file(sha, SEED_PATH)), label, label)
    if not git_rows:
        return rows
    text = commit_file(sha, OVERRIDES_PATH)
    try:
        overrides = parse_overrides(
            io.StringIO(text), "%s:%s" % (sha[:STAMP_SHA], OVERRIDES_PATH))
    except LedgerError as error:
        die(str(error))
    return rows + read_commits(rev=sha, overrides=overrides)


def staged_file(path, repo=REPO):
    """The text of `path` as the index stages it, or a refusal naming it:
    `--pending` reads the tree the commit will hold, as `--rev` reads a
    commit's."""
    try:
        return subprocess.check_output(
            ["git", "-C", repo, "cat-file", "blob", ":%s" % path],
            universal_newlines=True, stderr=subprocess.DEVNULL)
    except (subprocess.CalledProcessError, OSError):
        die("--pending: the index holds no %s, which the ledger of the "
            "pending commit reads from there" % path)


def diff_in_index(label, diff_blob, repo=REPO):
    """`diff_in_commit` for the pending commit, which has no tree yet: the
    path under adocs/data/ in the index whose blob id starts with
    `diff_blob`, or a LedgerError."""
    try:
        listing = subprocess.check_output(
            ["git", "-C", repo, "ls-files", "-s", "--", "adocs/data"],
            universal_newlines=True)
    except (subprocess.CalledProcessError, OSError) as error:
        raise LedgerError("%s: git ls-files failed: %s" % (label, error))
    for line in listing.splitlines():
        meta, _, path = line.partition("\t")
        if meta.split()[1].startswith(diff_blob):
            return path
    raise LedgerError("%s: the candidate was played from a working tree and "
                      "no file under adocs/data/ in the index has the blob id "
                      "%s, so nothing the commit holds rebuilds it"
                      % (label, diff_blob))


PENDING = "the pending commit"


def pending_row(message_path, repo=REPO):
    """The row the pending commit's message adds, or None for a message with
    no `SPRT |` line. Read as `git commit -F` records the message, trailing
    blanks dropped, and with git's `%s` for the subject, the first paragraph
    joined by spaces: the row is the one `git log` gives once it is made. A
    line of blanks ends that paragraph, as it does for git once stripped. A
    `#` line in it is refused (the header says why)."""
    try:
        with open(message_path) as handle:
            text = handle.read()
    except OSError as error:
        die("--pending: the message file cannot be read: %s" % error)
    lines = [line.rstrip() for line in text.split("\n")]
    while lines and not lines[0]:
        lines.pop(0)
    message = "\n".join(lines)
    if not re.search(r"^SPRT \|", message, re.M):
        return None
    first = lines[:lines.index("")] if "" in lines else lines
    hashed = [line for line in first if line.startswith("#")]
    if hashed:
        die("--pending: the message carries a result block and its first "
            "paragraph holds a line led by `#`, [%s]; it stays in the subject "
            "only under git's default cleanup for `git commit -F`, and "
            "`commit.cleanup=strip`, `--cleanup=strip` or `-e` drop it, so the "
            "run id the ledger reads would depend on how the commit is made: "
            "move the line out of the first paragraph" % hashed[0])
    subject = " ".join(first)
    try:
        row = parse_block(PENDING, subject, message)
        if row["diff_blob"]:
            diff_in_index(PENDING, row["diff_blob"], repo)
    except LedgerError as error:
        die(str(error))
    row["origin"] = PENDING
    row["pending"] = True
    return row


def read_pending(message_path, git_rows):
    """`--pending`'s sources: the seed as staged and, unless `git_rows` is
    false, `git log` from HEAD with the override file as staged and the
    message's own row after it."""
    label = ":" + SEED_PATH
    rows = parse_seed(io.StringIO(staged_file(SEED_PATH)), label, label)
    if not git_rows:
        return rows
    text = staged_file(OVERRIDES_PATH)
    try:
        overrides = parse_overrides(io.StringIO(text), ":" + OVERRIDES_PATH)
    except LedgerError as error:
        die(str(error))
    return rows + read_commits(rev="HEAD", overrides=overrides,
                               pending=pending_row(message_path))


def figures(rows):
    seconds = sorted(row["seconds"] for row in rows)
    total_seconds = sum(seconds)
    total_games = sum(row["games_n"] for row in rows)
    count = len(seconds)
    middle = (seconds[count // 2] if count % 2
              else (seconds[count // 2 - 1] + seconds[count // 2]) / 2.0)
    by_class = {}
    for name in ("fast", "slow"):
        members = [row["seconds"] for row in rows if row["class"] == name]
        by_class[name] = (len(members),
                          sum(members) / float(len(members)) if members else 0)
    return {
        "count": count,
        "mean": total_seconds / float(count),
        "median": middle,
        "games": total_games,
        "hours": total_seconds / 3600.0,
        "rate": total_games / (total_seconds / 3600.0),
        "fast": by_class["fast"],
        "slow": by_class["slow"],
    }


def word(number):
    return NUMBER_WORDS[number] if number < len(NUMBER_WORDS) else str(number)


def render_table(rows):
    out = ["| run | what it measured | wall | games | bounds | verdict |",
           "|---|---|---|---|---|---|"]
    for row in rows:
        out.append("| %s | %s | %s | %s | `%s` | %s |"
                   % (row["run"], row["what"], row["wall"], row["games"],
                      row["bounds"], row["verdict"]))
    return "\n".join(out)


def render_figures(rows):
    f = figures(rows)
    return ("**The ledger holds %s: mean %s, median %s, %d games in %.2f hours, "
            "%.1f an hour across the set.** **Fast class**, an effect outside "
            "the bounds interval -- %s runs, mean **%s**. **Slow class**, "
            "inside it, on a bound or a true zero -- %s runs, mean **%s**."
            % (word(f["count"]), hm(f["mean"]), hm(f["median"]), f["games"],
               f["hours"], f["rate"],
               word(f["fast"][0]), hm(f["fast"][1]),
               word(f["slow"][0]), hm(f["slow"][1])))


def render_stamp(rows):
    """The stamp "Where chesso stands" and "What this costs" carry, S359: the
    row count, the last row's run and the commit that closed it."""
    last = rows[-1] if rows else None
    if last is not None and last.get("pending"):
        die("--stamp names the commit that closed the ledger's last row, and "
            "the last row here is %s's own, %s, which has no sha until it is "
            "made" % (PENDING, last["run"]))
    if last is None or not last.get("commit"):
        die("--stamp names the commit that closed the ledger's last row, and "
            "the last row here is the seed's%s, which no commit closed"
            % ((", %s at %s" % (last["run"], last["origin"])) if last else ""))
    return ("from the ledger at %d rows, the last %s (`%s`)"
            % (len(rows), last["run"], last["commit"][:STAMP_SHA]))


def audit_seed_class(rows):
    """The seed's recorded class against what the rule would say. Evidence, not a gate."""
    out = ["%-14s %-17s %-6s %-6s %s"
           % ("run", "nelo", "seed", "rule", "")]
    for row in rows:
        nelo, nelo_err = parse_nelo(row["nelo"])
        elo0, elo1 = parse_bounds(row["bounds"])
        ruled = classify(nelo, nelo_err, elo0, elo1)
        out.append("%-14s %-17s %-6s %-6s %s"
                   % (row["run"], row["nelo"], row["class"], ruled,
                      "" if ruled == row["class"] else "DISAGREES"))
    return "\n".join(out)


OPTIONS = ("--table", "--figures", "--no-git", "--audit-seed-class",
           "--stamp")


def main(argv):
    want, rev, pending, args = set(), None, None, list(argv[1:])
    while args:
        arg = args.pop(0)
        if arg == "--pending":
            if not args or args[0].startswith("-"):
                die("--pending needs a message file: --pending <file>")
            if pending is not None:
                die("--pending given twice, [%s] and [%s]; one commit is "
                    "pending" % (pending, args[0]))
            pending = args.pop(0)
            continue
        if arg != "--rev":
            want.add(arg)
            continue
        if not args or args[0].startswith("-"):
            die("--rev needs a commit: --rev <commit>")
        if rev is not None:
            die("--rev given twice, [%s] and [%s]; the ledger is read at one "
                "commit" % (rev, args[0]))
        rev = args.pop(0)
    unknown = want - set(OPTIONS)
    if unknown:
        die("unknown option(s) %s; see the header for %s, --rev and --pending"
            % (", ".join(sorted(unknown)), ", ".join(OPTIONS)))
    if rev is not None and pending is not None:
        die("--rev and --pending are exclusive: the ledger is read at a "
            "commit, or as the pending commit leaves it")

    git_rows = "--no-git" not in want and "--audit-seed-class" not in want
    if rev is not None:
        rows = read_at(resolve_commit(rev), git_rows)
    elif pending is not None:
        rows = read_pending(pending, git_rows)
    else:
        rows = read_seed(SEED)
        if git_rows:
            rows = rows + read_commits()

    if "--audit-seed-class" in want:
        print(audit_seed_class(rows))
        return 0
    if "--stamp" in want:
        print(render_stamp(rows))
        return 0
    if "--table" in want:
        print(render_table(rows))
        return 0
    if "--figures" in want:
        print(render_figures(rows))
        return 0
    print(render_table(rows))
    print("")
    print(render_figures(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
