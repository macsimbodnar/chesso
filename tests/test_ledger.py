#!/usr/bin/env python3
"""The gate on tools/ledger.py, the SPRT ledger. S233, DEC-220.

TWO THINGS CAN BREAK IN IT and neither shows up anywhere else. The first is
the arithmetic over the seed: `adocs/plan.md`'s cost section is now that
script's output, so a wall time parsed wrong or a class counted twice moves
the mean, the median or a class mean silently, and every projection built on
them with it. The second is the parser: DEC-220's
block is hand-written into a commit message once per verdict, `git log` is the
only place that verdict then lives, and a parser that skips a line it does not
recognise loses a run instead of refusing to print.

So: the four figures and the row count over the seed file are goldens, and
every refusal the parser owes is a case. No build, no engine, and no git call
on this repository -- the figures run with `--no-git` so they stay put as
commits land, the parser cases feed `parse_block` synthetic messages
directly, and the cases that have to read commits (S256's working-tree diff,
S334's override keyed by a full sha, S359's `--rev` and `--pending`) build a
throwaway repository each. A few seconds, nearly all of it git.
"""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
for _name in subprocess.run(["git", "rev-parse", "--local-env-vars"], check=True,
                            stdout=subprocess.PIPE, text=True).stdout.split():
    os.environ.pop(_name, None)
# And none of the caller's git configuration (S420): no global and no system
# file, for git here and in every program this starts. DEV_MANUAL.md, "Test".
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "tools", "ledger.py")
SEED = os.path.join(ROOT, "adocs", "data", "ledger_seed.tsv")

sys.path.insert(0, os.path.join(ROOT, "tools"))
import ledger  # noqa: E402  (after the path is set, which is the point)


# A whole block in DEC-220's shape, one line per key, so a case can drop, bend
# or repeat exactly one of them. Numbers are S098 v3 leg 1's, which is the run
# `adocs/data/S098_v3_leg1_sprt.log` holds and the shape the real thing takes.
BLOCK = [
    ("SPRT", "SPRT | cand 8d60551 vs ref efdbc9b, 8+0.08, Hash=16, "
             "noob_3moves.epd, {0, 5} nElo"),
    ("Elo", "Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.65"),
    ("LLR", "LLR | 2.97 (-2.94, 2.94) -> H1"),
    ("Games", "Games | N: 14510 W: 4559 L: 4319 D: 5632, "
              "Ptnml [603, 1695, 2522, 1729, 706]"),
    ("Wall", "Wall | 6 h 49 m, 2129.6 games/h, forfeits 0"),
    ("Log", "Log | adocs/data/S098_v3_leg1_sprt.log"),
]

SUBJECT = "Record S098 v3 leg 1's H1 for the deeper re-search path"


def body(skip=None, bend=None, repeat=None):
    lines = ["the prose of the commit, which the parser ignores", ""]
    for name, line in BLOCK:
        if name == skip:
            continue
        lines.append(bend if name == bend_name(bend) else line)
        if name == repeat:
            lines.append(line)
    lines.append("Co-Authored-By: nobody <nobody@example.invalid>")
    return "\n".join(lines)


def bend_name(bend):
    return bend.split(" |", 1)[0] if bend else None


class LedgerFigures(unittest.TestCase):
    """The seed's arithmetic, and plan.md's cost section with it."""

    # GOLDEN, all five. Re-derive with
    #     python3 tools/ledger.py --no-git --figures
    # and, for the row count,
    #     python3 tools/ledger.py --no-git --table | tail -n +3 | wc -l
    # `adocs/data/ledger_seed.tsv`'s rows are never rewritten (DEC-220), so
    # these move only if the script's arithmetic moves -- which is the whole
    # reason they are here -- or a row is added. One was, at S256: S055's H0,
    # whose working-tree log no block can name (its header says why). The
    # twenty-row figures before it were mean 4 h 27 m, median 4 h 18 m, slow
    # mean 6 h 56 m, 199259 games in 89.20 hours, 2233.9 an hour. DEC-142.
    ROWS = 21
    MEAN = "4 h 30 m"
    MEDIAN = "4 h 26 m"
    FAST_MEAN = "1 h 58 m"
    SLOW_MEAN = "6 h 48 m"
    # The totals the same paragraph carries, from the same run.
    TOTALS = "210631 games in 94.64 hours, 2225.7 an hour"

    @classmethod
    def setUpClass(cls):
        cls.figures = subprocess.run(
            [sys.executable, SCRIPT, "--no-git", "--figures"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True, check=True).stdout.strip()
        cls.table = subprocess.run(
            [sys.executable, SCRIPT, "--no-git", "--table"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True, check=True).stdout.rstrip("\n").split("\n")

    def test_the_seed_holds_exactly_its_rows(self):
        self.assertEqual(len(ledger.read_seed(SEED)), self.ROWS)
        self.assertEqual(len(self.table) - 2, self.ROWS)

    def test_the_mean_and_median_are_the_recorded_goldens(self):
        self.assertIn("mean %s" % self.MEAN, self.figures)
        self.assertIn("median %s" % self.MEDIAN, self.figures)

    def test_the_two_class_means_are_the_recorded_goldens(self):
        self.assertIn("mean **%s**" % self.FAST_MEAN, self.figures)
        self.assertIn("mean **%s**" % self.SLOW_MEAN, self.figures)

    def test_the_totals_are_the_recorded_golden(self):
        self.assertIn(self.TOTALS, self.figures)

    def test_every_seed_row_is_in_one_of_the_two_classes(self):
        rows = ledger.read_seed(SEED)
        fast = [row for row in rows if row["class"] == "fast"]
        slow = [row for row in rows if row["class"] == "slow"]
        self.assertEqual(len(fast) + len(slow), self.ROWS)
        self.assertEqual((len(fast), len(slow)), (10, 11))

    def test_the_table_is_markdown_with_the_ledger_column_order(self):
        self.assertEqual(
            self.table[0],
            "| run | what it measured | wall | games | bounds | verdict |")
        for row in self.table[2:]:
            self.assertEqual(row.count(" | "), 5, row)


class ClassRule(unittest.TestCase):
    """fast when the nElo interval misses the bounds pair, slow when it meets it."""

    def test_far_outside_is_fast(self):
        self.assertEqual(ledger.classify(56.76, 18.44, 0.0, 5.0), "fast")
        self.assertEqual(ledger.classify(-13.40, 10.16, 0.0, 5.0), "fast")

    def test_inside_is_slow(self):
        self.assertEqual(ledger.classify(1.48, 5.26, 0.0, 5.0), "slow")

    def test_an_interval_reaching_a_bound_is_slow(self):
        # The rule's whole point: "on a bound" is a statement about the truth,
        # so an estimate whose interval touches the pair is not outside it.
        self.assertEqual(ledger.classify(7.44, 5.65, 0.0, 5.0), "slow")
        self.assertEqual(ledger.classify(6.00, 1.00, 0.0, 5.0), "slow")
        self.assertEqual(ledger.classify(6.01, 1.00, 0.0, 5.0), "fast")


class BlockParser(unittest.TestCase):
    """The six lines in, one ledger row out -- or a loud refusal."""

    def test_a_whole_block_parses_to_its_fields(self):
        row = ledger.parse_block("abc1234", SUBJECT, body())
        self.assertEqual(row["run"], "S098 v3 leg 1")
        self.assertEqual(row["what"], "the deeper re-search path")
        self.assertEqual(row["wall"], "6 h 49 m")
        self.assertEqual(row["seconds"], 6 * 3600 + 49 * 60)
        self.assertEqual(row["games"], "14510")
        self.assertEqual(row["bounds"], "{0, 5}")
        self.assertEqual(row["verdict"], "H1, +5.75 +/- 4.37")
        self.assertEqual(row["nelo"], "7.44 +/- 5.65")
        self.assertEqual(row["class"], "slow")
        self.assertEqual(row["source"], "adocs/data/S098_v3_leg1_sprt.log")

    def test_a_verdict_carried_by_two_commits_is_one_row(self):
        # S235's removal commit db1b6fa carried the result block its record
        # commit b13ecc6 already had, and the ledger printed S235 twice. A
        # block names its verdict by its pair and its log; the first commit
        # to carry it is the row, a later carrier is the same verdict.
        first = ledger.parse_block("b13ecc6", SUBJECT, body())
        again = ledger.parse_block("db1b6fa",
                                   "Remove S098 v3 leg 1's term, keep its record",
                                   body())
        other = ledger.parse_block("abc1234", SUBJECT,
                                   body(bend="SPRT | cand 1111111 vs ref "
                                        "2222222, 8+0.08, Hash=16, "
                                        "noob_3moves.epd, {0, 5} nElo"))
        rows = ledger.drop_repeated_verdicts([first, again, other])
        self.assertEqual([row["origin"] for row in rows],
                         ["commit b13ecc6", "commit abc1234"])

    def test_a_verdict_carried_again_at_eight_digits_is_one_row(self):
        # S451. `--short` printed eight digits here from 2026-12-10, so a
        # verdict recorded at seven can be carried again at eight, and a block
        # at eight parses. Two blocks alike in seven digits and apart in the
        # eighth are two verdicts: a prefix, not a cut at seven.
        def spelt(sha, cand, ref):
            return ledger.parse_block(
                sha, SUBJECT,
                body(bend="SPRT | cand %s vs ref %s, 8+0.08, Hash=16, "
                          "noob_3moves.epd, {0, 5} nElo" % (cand, ref)))
        first = spelt("b13ecc6", "8d60551", "efdbc9b")
        again = spelt("db1b6fa", "8d605510", "efdbc9b2")
        token = spelt("c0ffee1", "8d605510+0123456789ab", "efdbc9b2")
        self.assertEqual(again["verdict_key"][:2], ("8d605510", "efdbc9b2"))
        rows = ledger.drop_repeated_verdicts([first, again, token])
        self.assertEqual([row["origin"] for row in rows],
                         ["commit b13ecc6", "commit c0ffee1"])
        apart = spelt("abc1234", "8d605511", "efdbc9b2")
        rows = ledger.drop_repeated_verdicts([again, apart])
        self.assertEqual([row["origin"] for row in rows],
                         ["commit db1b6fa", "commit abc1234"])

    def test_a_working_tree_candidate_parses_with_its_diff_token(self):
        # S256. fastchess.sh names a candidate played from a dirty tree
        # `cand-<HEAD>+<hex>`, the hex the start of its saved diff's blob id,
        # and the block carries the same token. S055's verdict could carry
        # no block because its log named no sha at all.
        token = "4a7e8ce+0123456789ab"
        row = ledger.parse_block(
            "abc1234", SUBJECT,
            body(bend="SPRT | cand %s vs ref 4a7e8ce, 8+0.08, Hash=16, "
                      "noob_3moves.epd, {-5, 0} nElo" % token))
        self.assertEqual(row["verdict_key"][0], token)
        self.assertEqual(row["diff_blob"], "0123456789ab")

    def test_a_commit_candidate_owes_no_diff(self):
        row = ledger.parse_block("abc1234", SUBJECT, body())
        self.assertIsNone(row["diff_blob"])

    def test_a_token_with_an_empty_or_short_diff_hash_is_refused(self):
        for cand in ("4a7e8ce+", "4a7e8ce+0123", "4a7e8ce+01234567+89abcdef"):
            with self.assertRaises(ledger.LedgerError) as caught:
                ledger.parse_block(
                    "abc1234", SUBJECT,
                    body(bend="SPRT | cand %s vs ref 4a7e8ce, 8+0.08, "
                              "Hash=16, noob_3moves.epd, {-5, 0} nElo" % cand))
            self.assertIn("`SPRT |`", str(caught.exception))

    def test_no_verdict_prints_as_no_verdict(self):
        row = ledger.parse_block("abc1234", SUBJECT,
                                 body(bend="LLR | 0.41 (-2.94, 2.94) -> none"))
        self.assertEqual(row["verdict"], "**no verdict**")

    def test_a_missing_line_is_named(self):
        for name in ("Elo", "LLR", "Games", "Wall", "Log"):
            with self.assertRaises(ledger.LedgerError) as caught:
                ledger.parse_block("abc1234", SUBJECT, body(skip=name))
            self.assertIn("`%s |`" % name, str(caught.exception))

    def test_a_malformed_line_is_named(self):
        bad = [
            "SPRT | cand 8d60551 vs ref efdbc9b, 8+0.08, Hash=16, "
            "noob_3moves.epd, {0, 5}",              # no `nElo`
            "Elo | 5.75 +- 4.37, nElo 7.44 +/- 5.65",   # `+-`, not `+/-`
            "LLR | 2.97 (-2.94, 2.94) -> YES",          # not one of the three
            "Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695]",
            "Wall | 6 h 49 m, 2129.6 games/h",          # no forfeit count
            "Log | /tmp/somewhere_else.log",            # not under adocs/data
        ]
        for line in bad:
            with self.assertRaises(ledger.LedgerError) as caught:
                ledger.parse_block("abc1234", SUBJECT, body(bend=line))
            self.assertIn("`%s |`" % bend_name(line), str(caught.exception))

    def test_a_repeated_line_is_refused(self):
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.parse_block("abc1234", SUBJECT, body(repeat="Games"))
        self.assertIn("two `Games |` lines", str(caught.exception))

    def test_a_subject_with_no_step_id_is_refused(self):
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.parse_block("abc1234", "Record the verdict", body())
        self.assertIn("no S<nnn> run id", str(caught.exception))


class WorkingTreeDiff(unittest.TestCase):
    """A `+` token is only a row when its commit's tree holds the diff.

    The one git-backed case here, in a throwaway repository: the check reads a
    commit's tree, so a synthetic message cannot stand in for it.
    """

    def setUp(self):
        import shutil
        import tempfile
        self.repo = tempfile.mkdtemp(prefix="chesso-ledger-")
        # Before the first git command: a cleanup runs when setUp raises, a
        # tearDown does not (S456).
        self.addCleanup(shutil.rmtree, self.repo)
        os.makedirs(os.path.join(self.repo, "adocs", "data"))
        self.git("init", "-q")
        self.git("config", "user.email", "smoke@example.invalid")
        self.git("config", "user.name", "smoke")
        path = os.path.join(self.repo, "adocs", "data", "S997_candidate.diff")
        with open(path, "w") as handle:
            handle.write("diff --git a/src/x.cpp b/src/x.cpp\n")
        self.blob = self.git("hash-object", "--no-filters",
                             "adocs/data/S997_candidate.diff").strip()
        self.git("add", "adocs/data/S997_candidate.diff")
        self.git("commit", "-q", "-m", "with the diff")
        self.with_diff = self.git("rev-parse", "--short", "HEAD").strip()
        self.git("rm", "-q", "adocs/data/S997_candidate.diff")
        self.git("commit", "-q", "-m", "without it")
        self.without_diff = self.git("rev-parse", "--short", "HEAD").strip()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args),
                              stdout=subprocess.PIPE, check=True,
                              universal_newlines=True).stdout

    def test_the_diff_in_the_commit_tree_is_found_by_its_blob_id(self):
        self.assertEqual(
            ledger.diff_in_commit(self.with_diff, self.blob[:12], self.repo),
            "adocs/data/S997_candidate.diff")

    def test_a_commit_whose_tree_lacks_the_diff_is_refused(self):
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.diff_in_commit(self.without_diff, self.blob[:12], self.repo)
        self.assertIn(self.blob[:12], str(caught.exception))


class SubjectRule(unittest.TestCase):
    """How the run id and the description come out of the commit subject."""

    CASES = [
        ("Record S231's H1 for the null child's two-ply key",
         "S231", "the null child's two-ply key"),
        ("Record S231's verdict: the null child's two-ply key",
         "S231", "the null child's two-ply key"),
        ("Record S098 v3 leg 1's H0 for the re-search depth rule",
         "S098 v3 leg 1", "the re-search depth rule"),
        ("Record S210 F22's verdict, quiescence and dead positions",
         "S210 F22", "quiescence and dead positions"),
        ("Record S024 v1's no verdict", "S024 v1", "Record S024 v1's no verdict"),
    ]

    def test_each_subject_reads_out_as_expected(self):
        for subject, run, what in self.CASES:
            self.assertEqual(ledger.split_run_and_what(subject), (run, what),
                             subject)


# S334. S122's closing commit 1ffc96e as `git log` holds it: a subject not in
# the rule's form, which history keeps, so its row needs a recorded override.
S122_SUBJECT = "Ship S122's fitted king safety family on its H1 (S122, DEC-353)"
BROKEN = "Ship S098 v3 leg 1's deeper path on its H1 (S098, DEC-999)"
SHA_A = "0123456789abcdef0123456789abcdef01234567"
SHA_B = "89abcdef0123456789abcdef0123456789abcdef"


def commit_row(full, subject, message=None):
    """A row as `read_commits` builds one: `parse_block`'s, keyed by full sha."""
    row = ledger.parse_block(full[:7], subject, message or body())
    row["commit"] = full
    return row


def overrides_tsv(*rows, header="sha\twhat\tby"):
    return ("# a fixture override file\n%s\n" % header
            + "".join("\t".join(row) + "\n" for row in rows))


class OverrideFile(unittest.TestCase):
    """`read_overrides`: one description per full sha, or a loud refusal."""

    def read(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False)
        handle.write(text)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return ledger.read_overrides(handle.name)

    def refused(self, text, *needles):
        with self.assertRaises(ledger.LedgerError) as caught:
            self.read(text)
        for needle in needles:
            self.assertIn(needle, str(caught.exception))

    def test_a_well_formed_file_reads_by_full_sha(self):
        read = self.read(overrides_tsv((SHA_A, "the deeper path", "S334"),
                                       (SHA_B, "the other path", "DEC-999")))
        self.assertEqual(sorted(read), [SHA_A, SHA_B])
        self.assertEqual(read[SHA_A]["what"], "the deeper path")
        self.assertEqual(read[SHA_B]["by"], "DEC-999")

    def test_a_short_sha_is_refused(self):
        # An abbreviation is unique only for the history it was taken in, so
        # the key is the whole sha. The 40-character one above reads.
        for short in (SHA_A[:7], SHA_A[:12], SHA_A[:39]):
            self.refused(overrides_tsv((short, "the deeper path", "S334")),
                         short, "full")

    def test_a_sha_that_is_not_forty_lowercase_hex_is_refused(self):
        for bad in (SHA_A.upper(), "g" * 40, SHA_A + "8"):
            self.refused(overrides_tsv((bad, "the deeper path", "S334")),
                         bad, "full")

    def test_a_sha_listed_twice_is_ambiguous_and_refused(self):
        self.refused(overrides_tsv((SHA_A, "the deeper path", "S334"),
                                   (SHA_A, "a second reading", "S334")),
                     SHA_A, "twice")

    def test_an_empty_or_table_breaking_description_is_refused(self):
        for what in ("", "  ", "the deeper | path"):
            self.refused(overrides_tsv((SHA_A, what, "S334")), "what")

    def test_a_row_naming_no_step_or_decision_is_refused(self):
        for by in ("", "the coordinator", "S12", "DEC-12"):
            self.refused(overrides_tsv((SHA_A, "the deeper path", by)), "by")

    def test_a_bad_header_or_row_shape_is_refused(self):
        self.refused(overrides_tsv((SHA_A, "the deeper path", "S334"),
                                   header="sha\twhat"), "header")
        self.refused(overrides_tsv((SHA_A, "the deeper path")), "columns")

    def test_a_file_of_comments_alone_is_refused(self):
        # A header row with no override reads as no override; a file with no
        # header at all is a file that lost its shape.
        self.assertEqual(self.read(overrides_tsv()), {})
        self.refused("# a fixture override file\n# and nothing else\n",
                     "no header row")

    def test_a_missing_file_is_refused(self):
        missing = os.path.join(tempfile.mkdtemp(prefix="chesso-ledger-"),
                               "absent.tsv")
        self.addCleanup(os.rmdir, os.path.dirname(missing))
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.read_overrides(missing)
        self.assertIn("cannot be read", str(caught.exception))
        self.assertIn("absent.tsv", str(caught.exception))

    def test_the_committed_file_reads(self):
        self.assertTrue(ledger.read_overrides(ledger.OVERRIDES))


class OverrideRule(unittest.TestCase):
    """`apply_overrides`: only a verdict row whose subject breaks the rule."""

    OVERRIDE = {"what": "the deeper path", "by": "S334",
                "origin": "fixture.tsv:3"}

    def test_the_rule_garbles_the_subject_s122_closed_on(self):
        # The precondition every case below rests on: what the rule makes of
        # a subject outside its form, and of the real one.
        self.assertEqual(ledger.split_run_and_what(S122_SUBJECT),
                         ("S122", "Ship 's fitted king safety family on its H1 "
                                  "(S122, DEC-353)"))
        self.assertEqual(commit_row(SHA_A, BROKEN)["what"],
                         "Ship 's deeper path on its H1 (S098, DEC-999)")

    def test_an_override_replaces_the_description_and_nothing_else(self):
        row = commit_row(SHA_A, BROKEN)
        [overridden] = ledger.apply_overrides([row], {SHA_A: self.OVERRIDE})
        self.assertEqual(overridden["what"], "the deeper path")
        self.assertEqual(dict(overridden, what=row["what"]), row)

    def test_an_override_whose_sha_closes_no_verdict_is_refused(self):
        rows = [commit_row(SHA_A, BROKEN)]
        ledger.apply_overrides(rows, {SHA_A: self.OVERRIDE})
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.apply_overrides(rows, {SHA_B: self.OVERRIDE})
        self.assertIn(SHA_B, str(caught.exception))
        self.assertIn("closes no verdict", str(caught.exception))

    def test_an_override_on_a_later_carrier_of_a_verdict_is_refused(self):
        # db1b6fa's case (S235): a second commit carrying a verdict's block is
        # dropped as the same verdict, so it closes nothing the ledger prints.
        first = commit_row(SHA_A, BROKEN)
        again = commit_row(SHA_B, "Remove S098 v3 leg 1's term, keep its record")
        rows = ledger.drop_repeated_verdicts([first, again])
        ledger.apply_overrides(rows, {SHA_A: self.OVERRIDE})
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.apply_overrides(rows, {SHA_B: self.OVERRIDE})
        self.assertIn("closes no verdict", str(caught.exception))

    def test_an_override_on_a_subject_that_reads_out_cleanly_is_refused(self):
        # The same override the broken subject takes, on a subject in the
        # rule's form: refused, so overrides cannot restyle clean rows.
        ledger.apply_overrides([commit_row(SHA_A, BROKEN)],
                               {SHA_A: self.OVERRIDE})
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.apply_overrides([commit_row(SHA_A, SUBJECT)],
                                   {SHA_A: self.OVERRIDE})
        self.assertIn(SUBJECT, str(caught.exception))
        self.assertIn("already reads out", str(caught.exception))

    # Subjects in the rule's outward form that the parser still garbles: a
    # second verdict word or a second "for" at the head of the description is
    # stripped too. The fast check over S334 found them; an override there
    # must be accepted, or the row could never be fixed.
    GARBLED_IN_FORM = [
        ("Record S231's verdict: no verdict at the cap", "at the cap"),
        ("Record S231's H1: verdict stands", "stands"),
        ("Record S231's H1 for for x", "for x"),
    ]

    def test_a_subject_in_form_that_the_parser_garbles_takes_an_override(self):
        for subject, garbled in self.GARBLED_IN_FORM:
            row = commit_row(SHA_A, subject)
            self.assertEqual(row["what"], garbled, subject)
            [overridden] = ledger.apply_overrides([row], {SHA_A: self.OVERRIDE})
            self.assertEqual(overridden["what"], "the deeper path", subject)

    def test_which_subjects_read_out_cleanly(self):
        for subject, _, what in SubjectRule.CASES:
            self.assertEqual(ledger.subject_reads_cleanly(subject),
                             what != subject, subject)
        for subject in (S122_SUBJECT, BROKEN,
                        "Revert S289's null-move table guard on its H0 (DEC-309)",
                        "Record S022 verdict 1's H0: the exchange gate stays",
                        "Record S112's no-verdict at the cap: a zero",
                        "Remove S235's blended return, keep its record"):
            self.assertFalse(ledger.subject_reads_cleanly(subject), subject)
        for subject, _ in self.GARBLED_IN_FORM:
            self.assertFalse(ledger.subject_reads_cleanly(subject), subject)


class OverrideFromGitLog(unittest.TestCase):
    """The override matched against the full sha `git log` prints. S334.

    A throwaway repository: a commit without a block, one closing a verdict on
    a subject the rule cannot read, and one closing another on a clean one.
    """

    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="chesso-ledger-override-")
        self.addCleanup(__import__("shutil").rmtree, self.repo)
        self.git("init", "-q")
        self.git("config", "user.email", "smoke@example.invalid")
        self.git("config", "user.name", "smoke")
        self.no_block = self.commit("Start S098 v3 leg 1", "no block here")
        self.broken = self.commit(BROKEN, body())
        self.clean = self.commit(
            "Record S231's H1 for the null child's two-ply key",
            body(bend="SPRT | cand 1111111 vs ref 2222222, 8+0.08, Hash=16, "
                      "noob_3moves.epd, {0, 5} nElo"))

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args),
                              stdout=subprocess.PIPE, check=True,
                              universal_newlines=True).stdout

    def commit(self, subject, message):
        self.git("commit", "-q", "--allow-empty", "-m", subject, "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def overrides(self, *rows):
        path = os.path.join(self.repo, "overrides.tsv")
        with open(path, "w") as handle:
            handle.write(overrides_tsv(*rows))
        return path

    def test_without_an_override_the_row_reads_as_the_rule_has_it(self):
        rows = ledger.read_commits(self.repo, self.overrides())
        self.assertEqual([row["what"] for row in rows],
                         ["Ship 's deeper path on its H1 (S098, DEC-999)",
                          "the null child's two-ply key"])

    def test_the_override_is_read_by_the_full_sha(self):
        rows = ledger.read_commits(
            self.repo, self.overrides((self.broken, "the deeper path", "S334")))
        self.assertEqual([(row["run"], row["what"]) for row in rows],
                         [("S098 v3 leg 1", "the deeper path"),
                          ("S231", "the null child's two-ply key")])

    def test_a_commit_carrying_no_block_is_refused_loudly(self):
        path = self.overrides((self.no_block, "the deeper path", "S334"))
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), \
                self.assertRaises(SystemExit) as caught:
            ledger.read_commits(self.repo, path)
        self.assertEqual(caught.exception.code, 2)
        self.assertIn(self.no_block, stderr.getvalue())
        self.assertIn("closes no verdict", stderr.getvalue())

    def test_the_run_column_is_read_by_the_full_sha(self):
        # S337. A third verdict, its own pair, closed on a "verdict 1" subject.
        numbered = self.commit(VERDICT_ONE, body(bend=OTHER_PAIR))
        path = os.path.join(self.repo, "overrides.tsv")
        with open(path, "w") as handle:
            handle.write(overrides_tsv(
                (self.broken, "the deeper path", "S334"),
                (numbered, "the deeper path stays", "S337", "S098 v1"),
                header=RUN_HEADER))
        rows = ledger.read_commits(self.repo, path)
        self.assertEqual([(row["run"], row["what"]) for row in rows],
                         [("S098 v3 leg 1", "the deeper path"),
                          ("S231", "the null child's two-ply key"),
                          ("S098 v1", "the deeper path stays")])


# S337. 775dafd's and 7f46c0c's case: "verdict 1" is no run qualifier the rule
# reads, so the run loses its " v1" and the description keeps "1's H0: ".
VERDICT_ONE = "Record S098 verdict 1's H0: the deeper path stays"
RUN_HEADER = "sha\twhat\tby\trun"
OTHER_PAIR = ("SPRT | cand 3333333 vs ref 4444444, 8+0.08, Hash=16, "
              "noob_3moves.epd, {0, 5} nElo")


class OverrideRunFile(unittest.TestCase):
    """The optional `run` column of the override file. S337."""

    read = OverrideFile.read
    refused = OverrideFile.refused

    def test_the_run_column_reads_beside_the_three(self):
        read = self.read(overrides_tsv((SHA_A, "the deeper path", "S337",
                                        "S098 v1"),
                                       (SHA_B, "the other path", "S337"),
                                       header=RUN_HEADER))
        self.assertEqual(read[SHA_A]["run"], "S098 v1")
        self.assertEqual(read[SHA_A]["what"], "the deeper path")
        self.assertIsNone(read[SHA_B]["run"])

    def test_a_file_without_the_run_column_reads_no_run(self):
        read = self.read(overrides_tsv((SHA_A, "the deeper path", "S334")))
        self.assertIsNone(read[SHA_A]["run"])

    def test_every_run_form_the_subject_rule_reads_is_accepted(self):
        for run in ("S098", "S098 v1", "S098 v3 leg 1", "S210 F22"):
            read = self.read(overrides_tsv((SHA_A, "the deeper path", "S337",
                                            run), header=RUN_HEADER))
            self.assertEqual(read[SHA_A]["run"], run)

    def test_a_run_that_is_not_a_run_id_is_refused(self):
        # What `split_run_and_what` could never have read from a subject.
        for run in ("", " ", "S98", "S0981", "s098 v1", "S098v1", "S098 v",
                    " S098 v1", "S098 v1 ", "S098 verdict 1", "S098 V1",
                    "v1", "the deeper path"):
            self.refused(overrides_tsv((SHA_A, "the deeper path", "S337", run),
                                       header=RUN_HEADER),
                         "[%s]" % run, "not a run id")

    def test_a_run_cell_under_the_three_column_header_is_refused(self):
        self.refused(overrides_tsv((SHA_A, "the deeper path", "S337",
                                    "S098 v1")), "columns")

    def test_a_bad_run_header_or_row_shape_is_refused(self):
        for header in ("sha\twhat\trun\tby", "sha\twhat\tby\trun\tnote",
                       "sha\twhat\tby\tRun"):
            self.refused(overrides_tsv((SHA_A, "the deeper path", "S337"),
                                       header=header), "header")
        self.refused(overrides_tsv((SHA_A, "the deeper path", "S337",
                                    "S098 v1", "x"), header=RUN_HEADER),
                     "columns")
        self.refused(overrides_tsv((SHA_A, "the deeper path"),
                                   header=RUN_HEADER), "columns")


class OverrideRunRule(unittest.TestCase):
    """`apply_overrides` with a run: it corrects the row, or it is refused."""

    def override(self, what, run=None):
        return {"what": what, "by": "S337", "run": run,
                "origin": "fixture.tsv:3"}

    def test_the_rule_misreads_a_verdict_number_as_description(self):
        # The precondition: what the rule makes of "verdict 1", fixture and
        # real (775dafd's subject).
        self.assertEqual(ledger.split_run_and_what(VERDICT_ONE),
                         ("S098", "1's H0: the deeper path stays"))
        self.assertEqual(
            ledger.split_run_and_what(
                "Record S022 verdict 1's H0: the exchange gate stays"),
            ("S022", "1's H0: the exchange gate stays"))

    def test_a_run_override_replaces_the_run_and_description_and_nothing_else(self):
        row = commit_row(SHA_A, VERDICT_ONE)
        [overridden] = ledger.apply_overrides(
            [row], {SHA_A: self.override("the deeper path stays", "S098 v1")})
        self.assertEqual((overridden["run"], overridden["what"]),
                         ("S098 v1", "the deeper path stays"))
        self.assertEqual(dict(overridden, run=row["run"], what=row["what"]),
                         row)

    def test_a_run_override_alone_keeps_the_description_it_names(self):
        # A run that moves with the description the rule already reads: the
        # row still changes, so it is accepted.
        row = commit_row(SHA_A, VERDICT_ONE)
        [overridden] = ledger.apply_overrides(
            [row], {SHA_A: self.override(row["what"], "S098 v1")})
        self.assertEqual((overridden["run"], overridden["what"]),
                         ("S098 v1", row["what"]))

    def test_a_run_equal_to_the_rule_is_accepted_when_the_description_moves(self):
        row = commit_row(SHA_A, VERDICT_ONE)
        [overridden] = ledger.apply_overrides(
            [row], {SHA_A: self.override("the deeper path stays", "S098")})
        self.assertEqual((overridden["run"], overridden["what"]),
                         ("S098", "the deeper path stays"))

    def test_an_override_that_changes_nothing_is_refused(self):
        # The run the rule reads and the description it reads, written back:
        # it corrects nothing, as an override on a clean subject would not.
        # Without a run cell the same holds for the description alone.
        row = commit_row(SHA_A, VERDICT_ONE)
        for run in ("S098", None):
            ledger.apply_overrides(
                [row], {SHA_A: self.override("the deeper path stays", run)})
            with self.assertRaises(ledger.LedgerError) as caught:
                ledger.apply_overrides(
                    [row], {SHA_A: self.override(row["what"], run)})
            self.assertIn(SHA_A, str(caught.exception))
            self.assertIn("changes nothing", str(caught.exception))

    def test_a_run_naming_another_step_is_refused(self):
        # A typo in the step id would move the verdict to another step's row;
        # the cell may qualify the subject's step, never replace it.
        row = commit_row(SHA_A, "Record S022 verdict 1's H0: the gate stays")
        [overridden] = ledger.apply_overrides(
            [row], {SHA_A: self.override("the gate stays", "S022 v1")})
        self.assertEqual(overridden["run"], "S022 v1")
        for run in ("S032 v1", "S023 v1", "S220"):
            with self.assertRaises(ledger.LedgerError) as caught:
                ledger.apply_overrides(
                    [row], {SHA_A: self.override("the gate stays", run)})
            self.assertIn("[%s]" % run, str(caught.exception))
            self.assertIn("S022", str(caught.exception))
            self.assertIn("another step", str(caught.exception))

    def test_a_run_override_on_a_subject_that_reads_out_cleanly_is_refused(self):
        # S334's refusal holds with a run cell: a clean subject takes none.
        ledger.apply_overrides([commit_row(SHA_A, VERDICT_ONE)],
                               {SHA_A: self.override("the deeper path",
                                                     "S098 v3 leg 2")})
        with self.assertRaises(ledger.LedgerError) as caught:
            ledger.apply_overrides([commit_row(SHA_A, SUBJECT)],
                                   {SHA_A: self.override("the deeper path",
                                                         "S098 v3 leg 2")})
        self.assertIn("already reads out", str(caught.exception))


class LedgerAtRevision(unittest.TestCase):
    """`--rev <commit>`: the ledger as it stood at that commit, and `--stamp`,
    the stamp plan.md's standing and cost sections carry. S359.

    `tools/gate.sh` reads the ledger at the parent of the commit it judges,
    which is HEAD only in `--message` mode; by ref it is `<ref>^`, and the
    plain run reads `git log` from HEAD and both files from the working tree.
    So `--rev` reads all three out of the commit. A throwaway repository holds
    a copy of the script, which finds its repository from its own path, the
    seed and an override file, over five commits: the script and the seed
    alone; the override file added, header only; a verdict closed on a subject
    the rule garbles; a second verdict on a clean subject; an override row
    correcting the first. No git call on this repository.
    """

    FIRST = "Ship S997's first rule on its H1 (S997, DEC-998)"
    FIRST_GARBLED = "Ship 's first rule on its H1 (S997, DEC-998)"
    SECOND = "Record S996's H0 for the second rule"
    PAIR_1 = ("SPRT | cand 1111111 vs ref 2222222, 8+0.08, Hash=16, "
              "noob_3moves.epd, {0, 5} nElo")
    PAIR_2 = ("SPRT | cand 3333333 vs ref 4444444, 8+0.08, Hash=16, "
              "noob_3moves.epd, {0, 5} nElo")

    def setUp(self):
        import shutil
        self.repo = tempfile.mkdtemp(prefix="chesso-ledger-rev-")
        self.addCleanup(shutil.rmtree, self.repo)
        os.makedirs(os.path.join(self.repo, "tools"))
        os.makedirs(os.path.join(self.repo, "adocs", "data"))
        self.script = os.path.join(self.repo, "tools", "ledger.py")
        self.seed = os.path.join(self.repo, "adocs", "data", "ledger_seed.tsv")
        self.overrides = os.path.join(self.repo, "tools", "ledger_overrides.tsv")
        shutil.copy(SCRIPT, self.script)
        shutil.copy(SEED, self.seed)
        self.git("init", "-q")
        self.git("config", "user.email", "smoke@example.invalid")
        self.git("config", "user.name", "smoke")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "Start S998 with the seed alone")
        self.bare = self.head()
        self.write(self.overrides, overrides_tsv(header=RUN_HEADER))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "Add S998's override file")
        self.base = self.head()
        self.first = self.verdict(self.FIRST, self.PAIR_1)
        self.second = self.verdict(self.SECOND, self.PAIR_2)
        self.write(self.overrides, overrides_tsv(
            (self.first, "the first rule", "S359"), header=RUN_HEADER))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "Correct S997's ledger row (S359)")
        self.corrected = self.head()
        self.seed_rows = len(ledger.read_seed(SEED))

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args),
                              stdout=subprocess.PIPE, check=True,
                              universal_newlines=True).stdout

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    def write(self, path, text):
        with open(path, "w") as handle:
            handle.write(text)

    def verdict(self, subject, pair):
        self.git("commit", "-q", "--allow-empty", "-m", subject, "-m",
                 body(bend=pair))
        return self.head()

    def run_script(self, *args):
        return subprocess.run([sys.executable, self.script] + list(args),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True)

    def printed(self, *args):
        done = self.run_script(*args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def rows(self, *args):
        return self.printed(*(args + ("--table",))).rstrip("\n").split("\n")[2:]

    def test_each_commit_prints_the_ledger_as_it_stood_there(self):
        # git log read from the commit: no row closed after it. The override
        # file read from it: the first verdict garbled until the commit that
        # corrects it, and corrected from there on.
        self.assertEqual(len(self.rows("--rev", self.base)), self.seed_rows)
        at_first = self.rows("--rev", self.first)
        self.assertEqual(len(at_first), self.seed_rows + 1)
        self.assertTrue(at_first[-1].startswith(
            "| S997 | %s |" % self.FIRST_GARBLED), at_first[-1])
        at_second = self.rows("--rev", self.second)
        self.assertEqual(len(at_second), self.seed_rows + 2)
        self.assertEqual(at_second[-2], at_first[-1])
        self.assertTrue(at_second[-1].startswith("| S996 | the second rule |"))
        at_corrected = self.rows("--rev", self.corrected)
        self.assertEqual(len(at_corrected), self.seed_rows + 2)
        self.assertTrue(at_corrected[-2].startswith("| S997 | the first rule |"))
        self.assertEqual(at_corrected[-1], at_second[-1])
        # A revision is any name git resolves, a parent among them.
        self.assertEqual(self.rows("--rev", self.corrected + "^"), at_second)
        self.assertEqual(self.rows("--rev", self.second[:7]), at_second)

    def test_at_head_it_prints_byte_for_byte_what_the_plain_run_prints(self):
        for extra in ((), ("--table",), ("--figures",), ("--no-git",),
                      ("--audit-seed-class",), ("--stamp",)):
            self.assertEqual(self.printed("--rev", "HEAD", *extra),
                             self.printed(*extra), extra)
        self.assertEqual(self.printed("--rev", "HEAD"),
                         self.printed("--rev", self.corrected))

    def test_it_reads_the_two_files_as_committed_not_as_the_working_tree(self):
        # The override row taken out and the seed broken, neither committed:
        # the plain run reads both, `--rev HEAD` neither.
        committed = self.printed("--rev", "HEAD")
        self.write(self.overrides, overrides_tsv(header=RUN_HEADER))
        self.assertIn("| S997 | %s |" % self.FIRST_GARBLED, self.printed())
        self.assertEqual(self.printed("--rev", "HEAD"), committed)
        with open(self.seed, "a") as handle:
            handle.write("S995\ta row with too few cells\n")
        self.assertEqual(self.run_script().returncode, 2)
        self.assertEqual(self.printed("--rev", "HEAD"), committed)

    def test_a_revision_that_is_no_commit_is_refused(self):
        for args in (("--rev", "no-such-revision"), ("--rev",),
                     ("--rev", self.git("rev-parse", "HEAD^{tree}").strip())):
            done = self.run_script(*args)
            self.assertEqual(done.returncode, 2, args)
            self.assertIn("--rev", done.stderr, args)
            self.assertIn("commit", done.stderr, args)
            self.assertEqual(done.stdout, "", args)

    def test_a_commit_whose_tree_lacks_a_file_is_refused_by_name(self):
        # The plain run refuses a missing override file; so does `--rev` at a
        # commit whose tree holds none. `--no-git` reads no override.
        done = self.run_script("--rev", self.bare)
        self.assertEqual(done.returncode, 2)
        self.assertIn("tools/ledger_overrides.tsv", done.stderr)
        self.assertIn(self.bare[:7], done.stderr)
        self.assertEqual(len(self.rows("--rev", self.bare, "--no-git")),
                         self.seed_rows)

    def test_the_stamp_names_the_rows_the_last_run_and_its_commit(self):
        self.assertEqual(
            self.printed("--rev", self.first, "--stamp"),
            "from the ledger at %d rows, the last S997 (`%s`)\n"
            % (self.seed_rows + 1, self.first[:7]))
        self.assertEqual(
            self.printed("--rev", self.corrected, "--stamp"),
            "from the ledger at %d rows, the last S996 (`%s`)\n"
            % (self.seed_rows + 2, self.second[:7]))

    def test_a_stamp_over_the_seed_alone_is_refused(self):
        # A stamp names the commit its last row was closed in, and a seed row
        # was closed in none.
        for args in (("--stamp", "--no-git"), ("--rev", self.base, "--stamp")):
            done = self.run_script(*args)
            self.assertEqual(done.returncode, 2, args)
            self.assertIn("--stamp", done.stderr, args)
            self.assertIn("seed", done.stderr, args)
            self.assertEqual(done.stdout, "", args)


class LedgerOfThePendingCommit(unittest.TestCase):
    """`--pending <message file>`: the ledger the commit about to be made
    leaves. S359, after its fast check (F1).

    `tools/gate.sh --message` held plan.md to the ledger at HEAD alone, so a
    commit bringing an input no ledger prints -- an override row that
    corrects nothing, a block whose subject names no step -- passed, and
    every commit after it was refused. So the gate asks for the ledger the
    commit itself leaves: `git log` from HEAD, the seed and the override file
    as staged, and the row the message's own block adds, read as `git commit
    -F` records it, with nothing written into the repository. The throwaway
    repository is LedgerAtRevision's, its five commits ending at the
    correction; the messages are written outside it.
    """

    FIRST = LedgerAtRevision.FIRST
    FIRST_GARBLED = LedgerAtRevision.FIRST_GARBLED
    SECOND = LedgerAtRevision.SECOND
    PAIR_1 = LedgerAtRevision.PAIR_1
    PAIR_2 = LedgerAtRevision.PAIR_2
    PAIR_3 = ("SPRT | cand 5555555 vs ref 6666666, 8+0.08, Hash=16, "
              "noob_3moves.epd, {0, 5} nElo")
    PENDING_SUBJECT = "Record S995's H1 for the pending rule"

    git = LedgerAtRevision.git
    head = LedgerAtRevision.head
    write = LedgerAtRevision.write
    verdict = LedgerAtRevision.verdict
    run_script = LedgerAtRevision.run_script
    printed = LedgerAtRevision.printed
    rows = LedgerAtRevision.rows

    def setUp(self):
        import shutil
        LedgerAtRevision.setUp(self)
        self.messages = tempfile.mkdtemp(prefix="chesso-ledger-message-")
        self.addCleanup(shutil.rmtree, self.messages)

    def message(self, text, name="message.txt"):
        path = os.path.join(self.messages, name)
        self.write(path, text)
        return path

    def verdict_message(self, subject=PENDING_SUBJECT, pair=PAIR_3):
        return self.message("%s\n\n%s\n" % (subject, body(bend=pair)))

    def test_with_nothing_staged_and_no_block_it_prints_what_rev_head_prints(self):
        plain = self.message("A documentation commit\n\nNo functional change\n")
        for extra in ((), ("--table",), ("--figures",), ("--no-git",),
                      ("--audit-seed-class",), ("--stamp",)):
            self.assertEqual(self.printed("--pending", plain, *extra),
                             self.printed("--rev", "HEAD", *extra), extra)

    def test_it_reads_both_files_as_staged_not_from_head_or_the_working_tree(self):
        # The correction taken out of the override file and staged, then put
        # back in the working tree alone: the index garbles the first verdict
        # again, HEAD's file and the working tree's correct it.
        plain = self.message("Take the correction out\n")
        self.write(self.overrides, overrides_tsv(header=RUN_HEADER))
        self.git("add", "-A")
        self.write(self.overrides, overrides_tsv(
            (self.first, "the first rule", "S359"), header=RUN_HEADER))
        self.assertTrue(self.rows("--pending", plain)[-2].startswith(
            "| S997 | %s |" % self.FIRST_GARBLED))
        self.assertTrue(self.rows("--rev", "HEAD")[-2].startswith(
            "| S997 | the first rule |"))
        self.assertTrue(self.rows()[-2].startswith("| S997 | the first rule |"))
        # The seed's last row taken out and staged, then a broken row in the
        # working tree alone, which the plain run refuses.
        with open(self.seed) as handle:
            lines = handle.readlines()
        self.assertFalse(lines[-1].startswith("#"))
        self.write(self.seed, "".join(lines[:-1]))
        self.git("add", "-A")
        with open(self.seed, "a") as handle:
            handle.write("S995\ta row with too few cells\n")
        self.assertEqual(len(self.rows("--pending", plain)), self.seed_rows + 1)
        self.assertEqual(len(self.rows("--rev", "HEAD")), self.seed_rows + 2)
        self.assertEqual(self.run_script().returncode, 2)

    def test_a_staged_override_closing_no_verdict_is_refused_naming_the_index(self):
        self.write(self.overrides, overrides_tsv(
            (self.first, "the first rule", "S359"),
            (self.base, "a commit that carries no block", "S359"),
            header=RUN_HEADER))
        self.git("add", "-A")
        done = self.run_script("--pending", self.message("Add a row\n"))
        self.assertEqual(done.returncode, 2)
        self.assertIn(":tools/ledger_overrides.tsv:", done.stderr)
        self.assertIn("%s closes no verdict" % self.base, done.stderr)
        self.assertEqual(done.stdout, "")
        # The row is in the index alone: the ledger at HEAD still prints.
        self.printed("--rev", "HEAD")

    def test_the_message_block_adds_its_row_last(self):
        before = self.rows("--rev", "HEAD")
        after = self.rows("--pending", self.verdict_message())
        self.assertEqual(after[:-1], before)
        self.assertTrue(after[-1].startswith("| S995 | the pending rule |"),
                        after[-1])

    def test_it_is_the_row_git_log_gives_once_the_commit_is_made(self):
        # Blank lines before the subject, a first paragraph over two lines,
        # trailing blanks: `git commit -F` drops the blanks and git's `%s`
        # joins the paragraph, and so does `--pending`.
        path = self.message("\n\nRecord S995's H1\nfor the pending rule   \n\n%s\n\n\n"
                            % body(bend=self.PAIR_3))
        pending = self.printed("--pending", path)
        self.assertIn("| S995 | the pending rule |", pending)
        self.git("commit", "-q", "--allow-empty", "-F", path)
        self.assertEqual(self.printed("--rev", "HEAD"), pending)

    def test_a_subject_naming_no_step_is_refused(self):
        done = self.run_script("--pending", self.verdict_message(
            subject="Record the H1 for the pending rule"))
        self.assertEqual(done.returncode, 2)
        self.assertIn("carries no S<nnn> run id", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_line_of_blanks_ends_the_subject_as_it_does_for_git(self):
        # S359's second fast check, G1: `git commit -F` strips a line holding
        # only blanks to an empty one, which ends git's `%s` there, so a step
        # named after it is not in the subject. `--pending` refuses the
        # message exactly as the ledger of the commit made from it does.
        # Without that line the step joins the subject and the message passes.
        block = body(bend=self.PAIR_3)
        joined = self.message("Record the H1 for the pending rule\n(S995)\n\n%s\n"
                              % block, "joined.txt")
        self.assertIn("| S995 |", self.printed("--pending", joined))
        path = self.message("Record the H1 for the pending rule\n \t \n(S995)\n\n%s\n"
                            % block)
        pending = self.run_script("--pending", path)
        self.assertEqual(pending.returncode, 2, pending.stdout)
        self.assertIn("subject [Record the H1 for the pending rule] carries no "
                      "S<nnn> run id", pending.stderr)
        self.git("commit", "-q", "--allow-empty", "-F", path)
        committed = self.run_script("--rev", "HEAD")
        self.assertEqual(
            (committed.returncode, committed.stdout, committed.stderr),
            (pending.returncode, pending.stdout, pending.stderr))

    def test_a_hash_line_in_a_verdicts_first_paragraph_is_refused(self):
        # S359's second fast check, G2: `git commit -F` keeps a line led by
        # `#` and `commit.cleanup=strip` drops it, so the two give this
        # message two subjects, one naming the step and one not, and two
        # ledgers -- which `--pending` cannot tell apart, so it refuses.
        path = self.message("Record the H1 for the pending rule\n# S995\n\n%s\n"
                            % body(bend=self.PAIR_3))
        self.git("commit", "-q", "--allow-empty", "-F", path)
        self.assertEqual(self.git("log", "-1", "--format=%s").strip(),
                         "Record the H1 for the pending rule # S995")
        self.assertEqual(self.run_script("--rev", "HEAD").returncode, 0)
        self.git("reset", "-q", "--soft", "HEAD^")
        self.git("-c", "commit.cleanup=strip", "commit", "-q", "--allow-empty",
                 "-F", path)
        self.assertEqual(self.git("log", "-1", "--format=%s").strip(),
                         "Record the H1 for the pending rule")
        self.assertEqual(self.run_script("--rev", "HEAD").returncode, 2)
        self.git("reset", "-q", "--soft", "HEAD^")
        done = self.run_script("--pending", path)
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("first paragraph holds a line led by `#`, [# S995]",
                      done.stderr)
        self.assertIn("git's default cleanup for `git commit -F`", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_hash_line_past_the_first_paragraph_passes_under_either_cleanup(self):
        # G2's twin: the same line in the body. `git commit -F` keeps it and
        # `commit.cleanup=strip` drops it; the subject and the block are the
        # same either way, and so is the ledger, which `--pending` prints.
        path = self.message("%s\n\n# a note an editor would drop\n\n%s\n"
                            % (self.PENDING_SUBJECT, body(bend=self.PAIR_3)))
        pending = self.printed("--pending", path)
        self.assertIn("| S995 | the pending rule |", pending)
        self.git("commit", "-q", "--allow-empty", "-F", path)
        self.assertIn("\n# a note", self.git("log", "-1", "--format=%B"))
        self.assertEqual(self.printed("--rev", "HEAD"), pending)
        self.git("reset", "-q", "--soft", "HEAD^")
        self.git("-c", "commit.cleanup=strip", "commit", "-q", "--allow-empty",
                 "-F", path)
        self.assertNotIn("# a note", self.git("log", "-1", "--format=%B"))
        self.assertEqual(self.printed("--rev", "HEAD"), pending)

    def test_a_hash_line_in_a_message_with_no_block_is_not_refused(self):
        # G2's refusal is about the row a block adds; with no block there is
        # no row, and the message is read as `--rev HEAD` reads the tree.
        path = self.message("Take a note\n# kept by git commit -F\n\n"
                            "No functional change\n")
        self.assertEqual(self.printed("--pending", path),
                         self.printed("--rev", "HEAD"))

    def test_a_verdict_carried_again_adds_no_row(self):
        # The second verdict's block again, as a removal may carry it: the
        # first commit to carry a pair and log is the row (S235).
        path = self.verdict_message(
            subject="Remove S996's second rule, its H0 carried again",
            pair=self.PAIR_2)
        self.assertEqual(self.printed("--pending", path),
                         self.printed("--rev", "HEAD"))

    def test_a_working_tree_candidate_needs_its_diff_in_the_index(self):
        # S256's diff token, held to the tree the commit will hold.
        name = "adocs/data/S995_candidate.diff"
        self.write(os.path.join(self.repo, *name.split("/")),
                   "diff --git a/src/x.cpp b/src/x.cpp\n")
        blob = self.git("hash-object", "--no-filters", name).strip()
        path = self.verdict_message(pair=(
            "SPRT | cand 5555555+%s vs ref 6666666, 8+0.08, Hash=16, "
            "noob_3moves.epd, {0, 5} nElo" % blob[:12]))
        for staged in (False, True, False):
            if staged:
                self.git("add", name)
            done = self.run_script("--pending", path)
            if staged:
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn("| S995 | the pending rule |", done.stdout)
                # Committed, then out of the index: the next pass refuses it.
                self.git("commit", "-q", "-m", "Add S995's diff")
                self.git("rm", "-q", "--cached", name)
            else:
                self.assertEqual(done.returncode, 2, done.stdout)
                self.assertIn(blob[:12], done.stderr)
                self.assertIn("index", done.stderr)

    def test_a_stamp_over_the_pending_row_is_refused(self):
        done = self.run_script("--pending", self.verdict_message(), "--stamp")
        self.assertEqual(done.returncode, 2)
        self.assertIn("--stamp", done.stderr)
        self.assertIn("has no sha until it is made", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_pending_needs_one_readable_message_file_and_no_rev(self):
        path = self.message("A documentation commit\n")
        for args in (("--pending",), ("--pending", "--table"),
                     ("--pending", path, "--rev", "HEAD"),
                     ("--pending", path, "--pending", path),
                     ("--pending", os.path.join(self.messages, "absent.txt"))):
            done = self.run_script(*args)
            self.assertEqual(done.returncode, 2, args)
            self.assertIn("--pending", done.stderr, args)
            self.assertEqual(done.stdout, "", args)

    def test_it_writes_nothing_into_the_repository(self):
        # No commit-tree, no hash-object -w (S359's fast check ruled both
        # out): the object store and the index are byte for byte as they were.
        git_dir = os.path.join(self.repo, ".git")

        def state():
            found = []
            for top, _, files in os.walk(os.path.join(git_dir, "objects")):
                found += [os.path.join(top, name) for name in files]
            with open(os.path.join(git_dir, "index"), "rb") as handle:
                return sorted(found), handle.read()

        before = state()
        for path in (self.verdict_message(), self.message("Docs\n", "docs.txt")):
            for extra in ((), ("--table",), ("--figures",)):
                self.printed("--pending", path, *extra)
        self.assertEqual(state(), before)


class WallParsing(unittest.TestCase):
    def test_every_shape_the_seed_carries(self):
        self.assertEqual(ledger.wall_seconds("2 h 44 m"), 9840)
        self.assertEqual(ledger.wall_seconds("1 h 37 m 52 s"), 5872)
        self.assertEqual(ledger.wall_seconds("37 m 51 s"), 2271)
        self.assertEqual(ledger.wall_seconds("13 h 16 m 30 s"), 47790)

    def test_a_wall_time_that_parses_to_nothing_is_refused(self):
        with self.assertRaises(ledger.LedgerError):
            ledger.wall_seconds("a while")

    def test_the_minute_is_truncated_not_rounded(self):
        # plan.md's mean and median were written that way by hand and the
        # script reproduces them; 4 h 27 m 36 s is the seed's own mean.
        self.assertEqual(ledger.hm(4 * 3600 + 27 * 60 + 36), "4 h 27 m")
        self.assertEqual(ledger.hm(3900), "1 h 05 m")


if __name__ == "__main__":
    unittest.main(verbosity=2)
