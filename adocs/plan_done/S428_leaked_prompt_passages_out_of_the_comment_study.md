id:         S428
goal:       the comment study quotes no system prompt its own sources label as extracted or leaked (the owner, DEC-411 (5))
accepts:    (1) every passage of `adocs/comment_study.md` and `adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md` that quotes or paraphrases a source the notes label [P2] is listed by tool, then removed; the vendor-published quotations stay; (2) each conclusion of the study that rested on a removed passage is named, and either stands on what remains, said how, or is marked as no longer supported; (3) the provenance script's rows for the two files hold and it exits 0; the index check exits 0
touches:    adocs/comment_study.md, adocs/data/comment_study/, adocs/data/, adocs/plan_current/S385_provenance_audit_before_the_version.md
excludes:   the study's other sources; `src/`
decisions:  DEC-411
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-17, briefed by the coordinator (DEC-185)
done:       2026-12-17, by the subagent in the worktree `chesso-s428` at `f216bc06`, staged, nothing committed; the coordinator commits; two rounds, the second after the fast check. (1) The recorded `git grep` lists 63 hits in the study and `adocs/data/comment_study/`; 38 are removed whole or in part (7 in the study, 22 in the vendor notes, 9 in `community_practice.md`, which quotes the same extraction), 25 kept; each place says so in one sentence naming DEC-411 (5); a script shows every lost quoted string sits on a removed hit, so no [V] or [P1] quotation moved. (2) Each conclusion that leaned on a removed passage is named in the Work section with what it stands on; marked in place as no longer supported: "Cosa è attivo oggi non è determinato" twice, clause 6's sentence on removed code, the override's half on ids, the vendor takeaway's convergence sentence, an inference's second sentence and the claim on sourced comments; marked as standing for Codex only: the vendor takeaway's "leans against comments" and the study's "lo dicono già i default"; three inferences went with their passages. The study's rule lost a clause and its counts were re-derived by command, 214 words, 17 lines, 21 over the draft. (3) `adocs/data/S385_provenance.py` re-pins R036 and R119, the reason in each row, and exits 0 on a scratch commit of the round-two staged tree, the base script refusing it; `S414_index_check.py` exits 0. S385's F11 now describes the two phrases it quoted, on the coordinator's word in round two, which widened `touches:` by that file. `plan_prose_check.py` bare, `--prose`, `--citations`, `--touches`, `--gate` exit 0, `tests/test_plan_citations.py` OK, `git diff --cached --check` clean. No build and no suite, by the coordinator's brief: documents only, `src/` untouched. `DEV_MANUAL.md` and `MANUAL.md` checked, no change: neither names the study or its sources.

## Why

S385's F11: two documents of the comment study quote agent system prompts that their own notes label "prompt from
a third-party extraction or leak, provenance unverified". The owner chose to remove the passages (DEC-411 (5)).

## Order and price

Filler (DEC-171), documents only, with S419's document steps.

## Work, 2026-12-17

Done in the worktree `chesso-s428`, detached at `f216bc06`. No passage removed here is quoted in this file.

### The listing (accept (1))

The command reads the two named files and the whole `adocs/data/comment_study/` tree at the base, before any edit. Its
pattern holds the [P2] sources by name and URL (the extraction and the third-party collection), the label, the
extraction's version and file-name keys, the products the collection covers, and the study's words that lean on an
agent default. Its output is 63 hits, `path:line` at `f216bc06`; under each hit, indented, is the verdict given on
reading it, not output of the command.

```
git grep -n -i -E 'piebald|x1xhlol|system-prompts|\[P2\]|ccversion|why-only|claude( code)?(.s)? (prompt|text|says|and)|prompt (di|del) claude|\bthe prompt.s\b|\b(cursor|amp|devin|kiro|windsurf)\b|i default|defaults? (already|di|dell)|default agent|forbids' f216bc06 -- adocs/comment_study.md adocs/data/comment_study | cut -d: -f2,3
adocs/comment_study.md:22
    kept: the session's own coordinator prompt, read first-hand, not [P2]
adocs/comment_study.md:26
    kept: no prompt text
adocs/comment_study.md:38
    kept, note added: the label legend; defines [P2], quotes nothing
adocs/comment_study.md:74
    kept: a heading
adocs/comment_study.md:76
    REMOVED: three [P2] quotations and a clause citing the extraction's changelog; the [V] blog quote and the [P1] quotes stay
adocs/comment_study.md:98
    REMOVED: a [P2] quotation and its paraphrase; the project's count stays
adocs/comment_study.md:108
    REMOVED: the [P2] item of clause 5
adocs/comment_study.md:109
    REMOVED: the [P2] quotation of clause 6
adocs/comment_study.md:110
    REMOVED: the [P2] quotation of clause 7
adocs/comment_study.md:116
    kept: a conclusion, standing below
adocs/comment_study.md:123
    REMOVED: the rule's clause paraphrasing a [P2] prompt
adocs/comment_study.md:126
    REMOVED: two [P2] quotations
adocs/comment_study.md:173
    kept: "default" of the study, no prompt
adocs/data/comment_study/literature/benefit_incidents.md:35
    kept: "forbids" in a lexical list
adocs/data/comment_study/literature/benefit_incidents.md:212
    kept: a step file quoted
adocs/data/comment_study/literature/benefit_report.py:190
    kept: the same lexical list
adocs/data/comment_study/literature/benefit_rows.json:2282
    kept: a step file quoted
adocs/data/comment_study/literature/benefit_rows.py:262
    kept: a step file quoted
adocs/data/comment_study/literature/notes/community_practice.md:65
    REMOVED: a quotation from the extraction the vendor notes label [P2] (labelled [O,V] here)
adocs/data/comment_study/literature/notes/community_practice.md:66
    REMOVED: a second quotation from the same extraction
adocs/data/comment_study/literature/notes/community_practice.md:75
    kept: a study naming Cursor as a tool
adocs/data/comment_study/literature/notes/community_practice.md:177
    REMOVED: a table cell naming the [P2] prompt
adocs/data/comment_study/literature/notes/community_practice.md:178
    REMOVED: a table cell naming the [P2] file
adocs/data/comment_study/literature/notes/community_practice.md:200
    REMOVED: a quotation from the extraction
adocs/data/comment_study/literature/notes/community_practice.md:223
    REMOVED: a quotation from the extraction; the [V] plugin quote stays
adocs/data/comment_study/literature/notes/community_practice.md:229
    REMOVED: an inference paraphrasing the [P2] prompt; one independent sentence kept
adocs/data/comment_study/literature/notes/community_practice.md:307
    REMOVED: the [P2] prompt as an example
adocs/data/comment_study/literature/notes/community_practice.md:308
    REMOVED: an inference set against a [P2] quotation
adocs/data/comment_study/literature/notes/staleness_and_detection.md:188
    kept: a study naming agents
adocs/data/comment_study/literature/notes/staleness_and_detection.md:190
    kept: a study naming agents
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:3
    kept, note added: the label legend
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:43
    kept: heading of the [V] docs
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:44
    kept: [V] Cursor docs
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:46
    kept: [V] Windsurf docs
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:50
    REMOVED: the [P2] prompt in a contradiction
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:51
    kept: [V] docs lengths
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:63
    kept: [V] Amp manual
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:69
    REMOVED: a takeaway sentence paraphrasing [P2]; the convergence sentence marked
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:73
    REMOVED: heading of the [P2] subsection
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:74
    REMOVED: the extraction's own statement
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:75
    REMOVED: [P2] quotation
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:76
    REMOVED: [P2] quotation
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:77
    REMOVED: [P2] quotation
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:78
    REMOVED: [P2] changelog quotation
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:79
    REMOVED: [P2] quotation from the collection
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:90
    REMOVED: heading of the collection subsection
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:91
    REMOVED: [P2] quotations
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:92
    REMOVED: [P2] quotation
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:93
    REMOVED: [P2] quotation
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:94
    REMOVED: [P2] quotation
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:95
    REMOVED: a statement on a [P2] file's content
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:99
    REMOVED: two [P2] items of a contradiction; the [P1] items stay
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:100
    REMOVED: four [P2] items of a contradiction; the [V] and [P1] items stay
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:103
    REMOVED: the [P2] agent of an inference; its second sentence marked
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:104
    REMOVED: an inference resting on a [P2] quotation, whole
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:108
    REMOVED: the [P2] clause of a gap; "No vendor has published Claude Code's prompt" kept
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:161
    kept: an [R] repository file
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:169
    REMOVED: the [P2] clause of a contradiction
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:211
    kept: a paper on Cursor rules
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:248
    kept: Cursor as a harness in a blog test
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:251
    kept: [V] docs
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md:275
    REMOVED: the [P2] agent and "or sourced" of an inference
adocs/data/comment_study/report.md:366
    kept: the project's own report
```

38 hits removed whole or in part: 7 in `adocs/comment_study.md`, 22 in the vendor notes, 9 in
`adocs/data/comment_study/literature/notes/community_practice.md`. That third file quotes the same extraction by its
URL and labels it [O,V]; the brief asked to follow each [P2] source through the tree, and the file is in `touches:`.
25 hits are kept: the label legends, [V] documentation and [P1] prompts, studies that name an agent as a tool, and
the project's own records. A grep cannot see a paraphrase that names neither the source nor the product, so the
study and the vendor notes were also read whole, and `community_practice.md` read in every part that names a prompt,
Claude, Codex, a vendor or a default.

The rest of the tree: `git grep -l -i -E 'piebald|x1xhlol|system-prompts-and-models|claude-code-system-prompts|\[P2\]'
f216bc06` names seven files, the three above, this step file, `adocs/data/S385_provenance.py`, its table
`adocs/data/S385_provenance.tsv`, and S385's step file. A distinctive phrase of each removed quotation, searched with
`git grep -F` over every tracked file, is found outside the three files only in S385's step file, whose F11 quoted
two of them. Round two below replaces them by a description, on the coordinator's word. The table is S385's
reading at `7f54092` and quotes no prompt; it is not edited. Nothing under `adocs/plan_done/` or `adocs/audit/`
holds the material. The phrases are not written here because they would quote what was removed.

Each place that lost a passage says so in one sentence naming DEC-411 (5): the opening paragraph and the legend of
the study, the head of the vendor notes and of its prompt section, and most other places singly. The "What versus
why", "Direction" and Gaps rows of the vendor notes' prompt section rely on that section's head note.

**The vendor-published quotations stay byte for byte.** Every double-quoted string of the base file that the edited
file no longer holds, by base line:

```
for FILE in adocs/comment_study.md adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md \
            adocs/data/comment_study/literature/notes/community_practice.md; do python3 -I -B -c '
import re, subprocess, sys
base, path = sys.argv[1], sys.argv[2]
old = subprocess.run(["git", "show", base + ":" + path], capture_output=True, text=True, check=True).stdout
new = open(path, encoding="utf-8").read()
q = re.compile("\"[^\"]{4,}\"")
lost = sorted({n for n, l in enumerate(old.split("\n"), 1) for m in q.finditer(l) if m.group(0) not in new})
print(path, sum(len(q.findall(l)) for l in old.split("\n")), "quoted at base, lost on lines", lost)' f216bc06 $FILE; done
adocs/comment_study.md 92 quoted at base, lost on lines [76, 98, 109, 110, 126]
adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md 277 quoted at base, lost on lines [69, 74, 75, 76, 77, 78, 79, 91, 92, 93, 94, 95, 99, 104]
adocs/data/comment_study/literature/notes/community_practice.md 269 quoted at base, lost on lines [65, 66, 200, 223, 308]
```

Every line it names is a hit marked REMOVED above. The [V] and [P1] quotations on those same lines are kept, which
the script shows by not counting them as lost.

### Conclusions that rested on a removed passage (accept (2))

In `adocs/comment_study.md`:

- "Le politiche reali stanno nei system prompt, non nella documentazione": stands, on the [P1] Codex prompts quoted
  in the same paragraph and on Gemini CLI's own prompt text in the vendor notes.
- "Cosa è attivo oggi non è determinato": no longer supported; marked in place. What remains is the [V] blog on the
  July 2026 change and the session's own coordinator prompt, and neither says what is active now.
- "I default dei vendor divergono", the section's heading: stands, on OpenAI's own split ([P1], base against
  Codex-model) and Gemini's documentation sample ([V]) against Codex's base prompt.
- "Gli id non muoiono": stands on the project's own count, 0 of 4.513; the removed contrast carried no part of it.
- Clause 5, "Il consenso più largo": stands, on [R] HN, PostHog and Clean Code (second-hand), as before less one item.
- Clause 6, "Quelle critiche riguardano soprattutto codice rimosso": no longer supported; marked in place. The
  clause's verdict, "Aneddoto contro aneddoto", stands on the [R] reports on both sides.
- Clause 7, the "Contro" column: stands, on dotnet and Grafana [R] and the Vercel figure [M,V]; the verdict is
  unchanged.
- "La regola non dice \"write few comments\": lo dicono già i default": stands for Codex only, marked in place. Codex's
  base prompt ([P1], no inline comments unless requested) and its Codex-model prompts ("rare") remain; Gemini CLI's
  current text defers to workspace conventions and its v0.1.13 rule is superseded.
- The rule's "This overrides agent defaults" and "L'override serve, ed è stretto": the half on ids, tombstones and
  deciding numbers rested only on the removed passages and is marked no longer supported, as is "il testo attivo
  non è determinato" in the same paragraph. The half on comment density stands on the [V] blog and the session's own
  prompt. "Cambia senza preavviso" stands on the [V] blog's reversal and Gemini CLI's change between v0.1.13 and its
  current text ([P1]). §5's test of the override is a proposal and is unchanged.

In the vendor notes:

- The prompt section's takeaway, "Nearly all prompts converge": no longer supported; marked in place.
- "Default agent behaviour therefore already leans against comments": stands for Codex only, marked in place, on
  Codex's base and Codex-model prompts ([P1]); Gemini CLI's v0.1.13 rule is superseded by its current text.
- "What versus why" and "Direction": stand, on Codex-model against early Gemini CLI, and on Gemini's docs sample
  against Codex's base prompt.
- "Under Codex a rule requiring a comment is an against-prior rule": stands on Codex's base prompt; its second
  sentence is marked no longer supported. The inference on a repository that cites ids rested only on a removed
  passage and went with it.
- "Prompts change between versions without notice": stands, on Gemini CLI's v0.1.13 against current text and
  Codex's prompt families.
- Section 1's "Should an agent write comments by default?" and section 3's "References to issues": stand, on
  Gemini's docs sample against Codex, and on dotnet against PostHog's skill.
- The wording inference "Say what it overrides": stands for long comments against Codex's defaults; the claim that
  keeping sourced comments opposes a default is said in place to have lost its support.

In `community_practice.md`, which the study names among its sources:

- Camp "fewer comments": stands, on the Codex and Gemini CLI prompts and the HN reports.
- Pointer comments, "Against": stands on Anthropic's `comment-analyzer` quote alone.
- "Inline tombstones are widely disliked": stands, on the three HN reports in the same list.
- The inference on the prompt's objection: withdrawn but for its sentence on stable ids, which is independent and
  kept as untested. The inference setting Ousterhout against the prompt: withdrawn, marked.
- "Why, not what ... every side quotes it": stands, the kernel and the Gemini CLI prompt in the same notes.

### Counts

The rule in the study's §2 lost a clause, so its counts were re-derived by the commands that give the base's
numbers, 223 words, 17 lines at 80 columns, 30 over the draft's 193:

```
grep '^- COMMENTS:' adocs/comment_study.md | python3 -B -c "import sys,textwrap; t=sys.stdin.read().strip(); print(len(t.split()), len(textwrap.wrap(t,80,subsequent_indent='  ')), len(t.split())-193)"
f216bc06: 223 17 30
after:    214 17 21
```

The heading and "Le 21 parole in più" carry the new numbers. No other count in the study, its notes or
`adocs/data/README.md` counted the removed sources: the README's rows for `comment_study/` count four notes, still
four, and `git grep -n -i -E 'prompt|\[P2\]' adocs/data/README.md` finds no row about them.

### Provenance (accept (3))

`adocs/data/S385_provenance.py` pins both files. Their two rows change, the reason in the row itself: the
origin now says the [P2] passages were removed at S428, DEC-411 (5) joins the admitting decisions, the party drops
the third-party collections and extractions (R036's now also names the rule files of public repositories, papers and
blogs the note quotes), and the pin is the sha256 of the file as left here, read again. The
finding stays F11. `adocs/data/S385_provenance.tsv` is S385's reading at `7f54092` and is not rewritten.

On a scratch commit of the final staged tree (`git commit-tree $(git write-tree) -p HEAD`), at nice 10:
`python3 -I -B adocs/data/S385_provenance.py --commit <scratch> --out <scratch file>` exits 0, 2101 paths, 127 rows,
"every pin holding". The script as it stood at `f216bc06`, run on the same commit, exits 1 with "pinned bytes moved"
for R036 and R119, so the two rows had to change and the new pins are what hold.
`python3 -I -B adocs/data/S414_index_check.py --commit <scratch>` exits 0, `S414-INDEX-OK`; no file was added to
`adocs/data/`.

### Not proven

Whether a hit is a paraphrase of a [P2] source is a reading, not a tool's verdict; the grep only lists candidates.
Two prompt fragments that are not [P2] stay: the study's report of its own session's coordinator prompt, and a
practitioner's report in `community_practice.md` (HumanLayer) of text an agent injects, seen through a logging
proxy and labelled [R] there. Keeping the second is the coordinator's reading, the owner's to reverse: DEC-411 (5)
names sources the notes label extracted or leaked, and this one is labelled [R], a third party's report of text seen
through a logging proxy. The first was read first-hand and is not labelled extracted or leaked.

## Round two, 2026-12-17

The coordinator's fast check (`S428_review.md`) asked for three fixes and four nits; each was checked against its
source before it was applied.

- R036's party in `adocs/data/S385_provenance.py` names the rule files of public repositories, papers and blogs:
  the vendor notes quote all three. The two comment lines added above the rows in round one restated the origin and
  the admitting decision and are dropped.
- Two conclusions are marked in place as standing for Codex only: the vendor takeaway's "Default agent behaviour
  therefore already leans against comments", and the study's "lo dicono già i default". The notes themselves say
  Gemini CLI's current text defers to workspace conventions. The step file's two lines say the same.
- In the study, "Match its comment density" loses the hedge "se attivo": the hedge's ground was the removed
  changelog, and what remains, the [V] blog and the session's own prompt, both show the sentence. The note under the
  clause table says what was taken: a [P2] name in clause 5, quotations in clauses 6 and 7.
- S385's F11 quoted two of the removed phrases. On the coordinator's word, this step edits it, and `touches:` takes
  S385's step file for that reason alone: F11 now describes the two phrases as Claude Code's comment rules, says
  they were removed at S428 (DEC-411 (5)), and its "Shows it" reads `git grep -n '\[P2\]' 7f54092 --` on both
  files, which still lists the lines F11 names. Nothing else in S385's file changes.
- Not applied: the vendor notes' Gap "No vendor has published Claude Code's prompt" predates the step and stays.

Both pins were re-read with `sha256sum` after the edits. The checks of round one were run again on a scratch commit
of the round-two staged tree, with the same results: the provenance script exits 0 and the base script refuses
R036 and R119; the index check exits 0.
