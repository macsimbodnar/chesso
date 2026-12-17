#!/usr/bin/env python3
"""`adocs/status.md`'s close section and new decisions keep the size and form the owner ruled. S434.

WHY. S419 found where the documents grow: a status section per close that is
never dropped, and decisions of 43 lines at the median. The owner ruled the
size of the one and the form of the other (DEC-409 (1) and (4)); a cut without
a check is undone by the next close.

WHAT IS HELD, on the tree.
1. `adocs/status.md` holds exactly one dated section, and it is the close
   section, `## Last close: <date> ...`. A dated section is a heading carrying
   a `YYYY-MM-DD` date. Parked's heading is not one: its date is that of its
   last pruning, not of a close. A close heading that loses its date or its
   words is red, as "no close section", and never passes unseen.
2. That section runs to at most ten lines. A line is a line of the file as it
   is wrapped, from the heading to the line before the next heading of its
   level or higher, the heading and blank lines counted. This is the measure
   S419's inventory gave the owner ("the newest is 12 lines",
   `adocs/data/S419_documents.py` `status_stats`), and DEC-409 (1)'s ten
   answered it.
3. Every decision numbered DEC-406 or later, but DEC-440 to DEC-445, is in the
   short form: the heading `## DEC-nnn  YYYY-MM-DD  title`, then the fields
   `Tags:`, `Decision:` and `Why:`, each once and in that order and no other
   (so no `Context:`, `Rejected:` or `Consequences:`), and a `Why:` of one
   sentence. Only a `**VOID` banner may stand between the heading and `Tags:`.
   An entry runs to the next heading of level one or two, so a deeper heading
   or a `---` rule inside it hides no field. Every line opening with `#` that
   names a decision from DEC-406 on, however spelt (`### DEC-447`,
   `## DEC 447`, single spaces), is the exact heading or a failure. After the
   first entry from DEC-406 on, every level one or two heading is an exact
   entry heading with an id from DEC-406 on that no earlier entry holds.

ONE SENTENCE. Each code span reads as one capitalised word, so a sentence
opening with one is counted. A sentence ends at `.`, `!` or `?`, after any
closing quote, bracket or emphasis, followed by white space and then a
character that is not a lower-case letter. So a decimal (`11.8`,
`1.5e-6`), a file name (`S440_suite.txt`) and an id (`DEC-409 (4)`) end no
sentence, and neither does one of the abbreviations in `ABBREVIATIONS`.

NOT HELD. The `Decision:` field's "by whom" and its length, and the length
of the one sentence in `Why:`; the content of `status.md` beyond the close
section; any decision before DEC-406, an id used twice there among them; a
sentence that ends and is followed by a lower-case word; the
manual-paragraph line of S434, a proposal until the owner's yes to S437's
hunk.

Each rule is first shown red on planted text, and its green twin beside it.
Standard library only; no git, nothing built.

    test_document_size.py [<source root>]
"""

import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    ROOT = os.path.abspath(sys.argv.pop(1))

# DEC-409 (1): one section per close, the newest kept, of at most ten lines.
MAX_CLOSE_SECTIONS = 1
MAX_CLOSE_LINES = 10
# DEC-409 (4): the short form from DEC-406 on.
FIRST_SHORT = 406
# DEC-446 (4): written long after DEC-409 (4), kept as committed; the only exceptions.
LONG_FORM_KEPT = frozenset(range(440, 446))
SHORT_FIELDS = ["Tags", "Decision", "Why"]
ABBREVIATIONS = ("e.g.", "i.e.", "cf.", "vs.", "viz.")

DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
HEADING = re.compile(r"^(#{1,6}) (.*)$")
CLOSE = re.compile(r"^## Last close: .*\b\d{4}-\d{2}-\d{2}\b")
NOT_A_CLOSE = ("Parked",)
FENCE = re.compile(r"^\s*```")

ENTRY = re.compile(r"^## DEC-(\d+)\b")
# Any line opening with `#` that names a decision by number, however spelt.
NAMES_DEC = re.compile(r"^#.*?\bDEC\W{0,3}(\d+)", re.I)
ENTRY_FORM = re.compile(r"^## DEC-\d{3,}  \d{4}-\d{2}-\d{2}  \S")
FIELD = re.compile(r"^([A-Z][A-Za-z]*):(\s|$)")
CODE = re.compile(r"`[^`\n]*`")
BOUNDARY = re.compile(r"[.!?][\"')\]*_]*\s+(?=[^\sa-z])")


def headings(lines):
    """[(index, level, text)] of the markdown headings outside fences."""
    out, fenced = [], False
    for i, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
            continue
        m = HEADING.match(line)
        if m and not fenced:
            out.append((i, len(m.group(1)), m.group(2)))
    return out


def status_problems(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    heads = headings(lines)
    dated = [h for h in heads if DATE.search(h[2]) and not h[2].startswith(NOT_A_CLOSE)]
    problems = []
    closes = [h for h in dated if CLOSE.match(lines[h[0]])]
    for i, _, _ in dated:
        if not CLOSE.match(lines[i]):
            problems.append("a dated section that is not the close: line %d: %s" % (i + 1, lines[i]))
    if not closes:
        problems.append("no close section: no heading reads `## Last close: <date>`")
        return problems
    if len(dated) > MAX_CLOSE_SECTIONS:
        problems.append("%d dated sections, at most %d (DEC-409 (1))" % (len(dated), MAX_CLOSE_SECTIONS))
    i, level, _ = closes[0]
    end = next((j for j, lv, _ in heads if j > i and lv <= level), len(lines))
    if end - i > MAX_CLOSE_LINES:
        problems.append("the close section at line %d runs %d lines, at most %d (DEC-409 (1))"
                        % (i + 1, end - i, MAX_CLOSE_LINES))
    return problems


def entries(text):
    """[(id, heading, [body lines])] for every `## DEC-` heading. An entry runs to the next heading of level one or
    two; a deeper heading or a `---` rule inside it hides no field below."""
    out, cur = [], None
    for line in text.split("\n"):
        m = ENTRY.match(line)
        if m:
            cur = (int(m.group(1)), line, [])
            out.append(cur)
        elif line.startswith(("# ", "## ")):
            cur = None
        elif cur is not None:
            cur[2].append(line)
    return out


def malformed_headings(text):
    """Lines opening with `#` that name a decision from DEC-406 on and are not the exact entry heading."""
    out = []
    for line in text.split("\n"):
        m = NAMES_DEC.match(line)
        if m and int(m.group(1)) >= FIRST_SHORT and not ENTRY_FORM.match(line):
            out.append(line)
    return out


def fields(body):
    """([(name, joined text)], text before the first field)."""
    out, before = [], []
    for line in body:
        m = FIELD.match(line)
        if m:
            out.append([m.group(1), line[m.end(1) + 1:].strip()])
        elif out:
            if line.strip():
                out[-1][1] += " " + line.strip()
        elif line.strip():
            before.append(line.strip())
    return [tuple(f) for f in out], " ".join(before)


def sentences(text):
    # A code span reads as one capitalised word, so a sentence opening with one still counts.
    flat = CODE.sub("Code", text.strip())
    count = 1
    for m in BOUNDARY.finditer(flat):
        word = flat[:m.start() + 1].split()[-1].lower()
        if not word.endswith(ABBREVIATIONS):
            count += 1
    return count


def new_entry_problems(text):
    """After the first entry from DEC-406 on, every level one or two heading must open a new entry: the exact form,
    an id from DEC-406 on that no earlier entry holds. Unused, not ascending: a merge from the second machine may
    append a lower free id (DEC-440 to DEC-442 came that way)."""
    out, seen, started = [], set(), False
    for line in text.split("\n"):
        m = ENTRY.match(line)
        if started and line.startswith(("# ", "## ")):
            if not (m and ENTRY_FORM.match(line) and int(m.group(1)) >= FIRST_SHORT and int(m.group(1)) not in seen):
                out.append("after DEC-%03d's entry, a heading that opens no new entry: %s" % (FIRST_SHORT, line))
        if m:
            seen.add(int(m.group(1)))
            started = started or int(m.group(1)) >= FIRST_SHORT
    return out


def decision_problems(text):
    problems = ["heading not `## DEC-nnn  YYYY-MM-DD  title`: %s" % line for line in malformed_headings(text)]
    problems += new_entry_problems(text)
    for num, head, body in entries(text):
        if num < FIRST_SHORT or num in LONG_FORM_KEPT:
            continue
        name = "DEC-%03d" % num
        found, before = fields(body)
        if before and not before.startswith("**VOID"):
            problems.append("%s: text before `Tags:` that is no VOID banner" % name)
        names = [f[0] for f in found]
        for f in names:
            if f not in SHORT_FIELDS:
                problems.append("%s: a `%s:` field, not in the short form (DEC-409 (4))" % (name, f))
        if [f for f in names if f in SHORT_FIELDS] != SHORT_FIELDS:
            problems.append("%s: fields %s, the short form is %s" % (name, names, SHORT_FIELDS))
        for f, value in found:
            if f == "Why" and sentences(value) != 1:
                problems.append("%s: a `Why:` of %d sentences, one (DEC-409 (4))" % (name, sentences(value)))
    return problems


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


CLOSE_OK = ("# Status\n\nUpdated: 2026-12-17.\n\n"
            "## Last close: 2026-12-17 02:11, S432\n\n"
            "- **S432 closed**: one.\n"
            "  two.\n"
            "- three.\n\n"
            "## In progress\n\n- S385.\n\n"
            "## Parked (pruned on 2026-12-16 by S432)\n\n- an item.\n")

SHORT = ("## DEC-%d  2026-12-17  A short entry\n"
         "Tags:         docs, s434\n"
         "Decision:     By the owner, 2026-12-17. The rule holds.\n"
         "Why:          The figure is 11.8 times the bound at 1.5e-6, in `S440_suite.txt`, e.g. as\n"
         "              DEC-409 (4) sets it.\n")

LONG = ("## DEC-%d  2026-12-11  A long entry\n"
        "Tags:         macbook, gate\n"
        "Context:      What forced it.\n"
        "Decision:     By the owner.\n"
        "Why:          The owner's word.\n"
        "Rejected:     Another way.\n"
        "Consequences: What it constrains.\n")


class Status(unittest.TestCase):
    def test_the_tree(self):
        problems = status_problems(read("adocs/status.md"))
        self.assertFalse(problems, "\n" + "\n".join(problems))

    def test_planted_one_close_is_green(self):
        self.assertEqual(status_problems(CLOSE_OK), [])

    def test_two_close_sections_are_red(self):
        planted = CLOSE_OK.replace("## In progress",
                                   "## 2026-12-16 22:28: S126 closed\n\n- old.\n\n## In progress")
        problems = status_problems(planted)
        self.assertTrue(any("2 dated sections" in p for p in problems), problems)
        self.assertTrue(any("not the close" in p and "S126 closed" in p for p in problems), problems)

    def test_a_second_section_in_the_same_form_is_red(self):
        planted = CLOSE_OK.replace("## In progress",
                                   "## Last close: 2026-12-16 22:28, S126\n\n- old.\n\n## In progress")
        problems = status_problems(planted)
        self.assertTrue(any("2 dated sections" in p for p in problems), problems)

    def test_ten_lines_green_eleven_red(self):
        # CLOSE_OK's section is 6 lines, its heading and two blank lines among them.
        ten = CLOSE_OK.replace("- three.\n", "- three.\n- 7\n- 8\n- 9\n- 10\n")
        self.assertEqual(status_problems(ten), [])
        eleven = CLOSE_OK.replace("- three.\n", "- three.\n- 7\n- 8\n- 9\n- 10\n- 11\n")
        problems = status_problems(eleven)
        self.assertTrue(any("runs 11 lines" in p for p in problems), problems)

    def test_a_subheading_inside_the_close_counts(self):
        planted = CLOSE_OK.replace("- three.\n", "- three.\n### more\n- 8\n- 9\n- 10\n- 11\n")
        problems = status_problems(planted)
        self.assertTrue(any("runs 11 lines" in p for p in problems), problems)

    def test_no_close_section_is_red(self):
        for heading in ("## Last close, S432", "## Newest close: 2026-12-17 02:11, S432", "## Status of the night"):
            with self.subTest(heading=heading):
                planted = CLOSE_OK.replace("## Last close: 2026-12-17 02:11, S432", heading)
                problems = status_problems(planted)
                self.assertTrue(any(p.startswith("no close section") for p in problems), problems)

    def test_a_heading_in_a_fence_is_not_a_section(self):
        planted = CLOSE_OK.replace("## In progress", "```\n## 2026-12-16 x\n```\n## In progress")
        self.assertEqual(status_problems(planted), [])


class Decisions(unittest.TestCase):
    def test_the_tree(self):
        text = read("adocs/decisions.md")
        read_ids = [n for n, _, _ in entries(text) if n >= FIRST_SHORT and n not in LONG_FORM_KEPT]
        self.assertIn(FIRST_SHORT, read_ids)
        problems = decision_problems(text)
        self.assertFalse(problems, "\n" + "\n".join(problems))

    def test_planted_short_entry_is_green(self):
        self.assertEqual(decision_problems(SHORT % 447), [])

    def test_banned_fields_are_red(self):
        for field in ("Context", "Rejected", "Consequences"):
            with self.subTest(field=field):
                planted = (SHORT % 447).replace("Why:", "%s: Something.\nWhy:" % field)
                problems = decision_problems(planted)
                self.assertTrue(any("`%s:` field" % field in p for p in problems), problems)

    def test_two_sentences_are_red(self):
        planted = (SHORT % 447).replace("sets it.", "sets it. A second sentence follows.")
        problems = decision_problems(planted)
        self.assertTrue(any("of 2 sentences" in p for p in problems), problems)

    def test_missing_why_is_red(self):
        planted = "\n".join(line for line in (SHORT % 447).split("\n")
                            if not line.startswith(("Why:", "              DEC-409")))
        problems = decision_problems(planted)
        self.assertTrue(any("fields ['Tags', 'Decision']" in p for p in problems), problems)

    def test_long_entry_excepted_only_under_its_ids(self):
        for num in sorted(LONG_FORM_KEPT):
            self.assertEqual(decision_problems(LONG % num), [], num)
        problems = decision_problems(LONG % 447)
        for field in ("Context", "Rejected", "Consequences"):
            self.assertTrue(any("`%s:` field" % field in p for p in problems), problems)

    def test_entries_before_406_are_not_read(self):
        self.assertEqual(decision_problems(LONG % 405), [])
        self.assertNotEqual(decision_problems(LONG % 406), [])

    def test_void_banner_passes(self):
        planted = (SHORT % 447).replace("Tags:", "**VOID, 2026-12-18 -- superseded by DEC-448.** Read it.\n\nTags:", 1)
        self.assertEqual(decision_problems(planted), [])

    def test_a_heading_inside_an_entry_hides_no_field(self):
        for rule in ("### Rejected options", "---"):
            with self.subTest(rule=rule):
                planted = (SHORT % 447) + rule + "\nRejected:     Other.\nConsequences: More.\n"
                problems = decision_problems(planted)
                self.assertTrue(any("`Rejected:` field" in p for p in problems), problems)
                self.assertTrue(any("`Consequences:` field" in p for p in problems), problems)

    def test_malformed_heading_is_red(self):
        for head in ("### DEC-447  2026-12-17  A short entry", "## DEC 447  2026-12-17  A short entry",
                     "## DEC-447 2026-12-17 A short entry", "## DEC-447  2026-12-17"):
            with self.subTest(head=head):
                planted = (SHORT % 446) + "\n" + (SHORT % 447).replace("## DEC-447  2026-12-17  A short entry", head)
                problems = decision_problems(planted)
                self.assertTrue(any("heading not" in p for p in problems), problems)
        self.assertEqual(decision_problems((SHORT % 446) + "\n" + (SHORT % 447)), [])
        # After an excepted entry a deeper heading would fold its fields into that entry unread; only the spelling
        # rule, case-blind, sees it.
        planted = (LONG % 445) + (SHORT % 447).replace("## DEC-447", "### dec-447")
        problems = decision_problems(planted)
        self.assertTrue(any("### dec-447" in p for p in problems), problems)

    def test_every_heading_after_406_is_a_new_entry(self):
        for head in ("## DEC-nnn  2026-12-17  A short entry", "## DEC-47  2026-12-17  A short entry", "## A title",
                     "## dec-447  2026-12-17  A short entry", "## DEC-446  2026-12-17  A short entry"):
            with self.subTest(head=head):
                planted = (SHORT % 446) + "\n" + (SHORT % 447).replace("## DEC-447  2026-12-17  A short entry", head)
                problems = decision_problems(planted)
                self.assertTrue(any(head in p for p in problems), problems)
        # A merge may append a free id lower than the last one (DEC-440 to DEC-442 came that way).
        self.assertEqual(decision_problems((SHORT % 447) + "\n" + (SHORT % 430)), [])

    def test_text_before_tags_is_red(self):
        planted = (SHORT % 447).replace("Tags:", "What forced it, unlabelled.\nTags:", 1)
        problems = decision_problems(planted)
        self.assertTrue(any("text before `Tags:`" in p for p in problems), problems)

    def test_fields_once_each_in_order(self):
        lines = (SHORT % 447).split("\n")
        swapped = "\n".join([lines[0], lines[2], lines[1]] + lines[3:])
        twice = (SHORT % 447) + "Why:          Once more.\n"
        for planted in (swapped, twice):
            with self.subTest(planted=planted):
                problems = decision_problems(planted)
                self.assertTrue(any("the short form is" in p for p in problems), problems)

    def test_sentence_reading(self):
        cases = [("One. Two.", 2), ("One? Two!", 2), ("Quoted \"one.\" Two.", 2), ("One. 12 games.", 2),
                 ("A **bold.** Two.", 2), ("At 11.8 and 1.5e-6, in `a. B`, e.g. DEC-409 (4).", 1),
                 ("Ends in `S440_suite.txt`, read (S407).", 1), ("One; two. three.", 1),
                 ("One. `x` two.", 2)]
        for text, count in cases:
            with self.subTest(text=text):
                self.assertEqual(sentences(text), count)


if __name__ == "__main__":
    unittest.main(verbosity=1)
