id:         S428
goal:       the comment study quotes no system prompt its own sources label as extracted or leaked (the owner, DEC-411 (5))
accepts:    (1) every passage of `adocs/comment_study.md` and `adocs/data/comment_study/literature/notes/vendor_guidance_and_context_files.md` that quotes or paraphrases a source the notes label [P2] is listed by tool, then removed; the vendor-published quotations stay; (2) each conclusion of the study that rested on a removed passage is named, and either stands on what remains, said how, or is marked as no longer supported; (3) the provenance script's rows for the two files hold and it exits 0; the index check exits 0
touches:    adocs/comment_study.md, adocs/data/comment_study/, adocs/data/
excludes:   the study's other sources; `src/`
decisions:  DEC-411
closes:
paused_by:
author:
done:

## Why

S385's F11: two documents of the comment study quote agent system prompts that their own notes label "prompt from
a third-party extraction or leak, provenance unverified". The owner chose to remove the passages (DEC-411 (5)).

## Order and price

Filler (DEC-171), documents only, with S419's document steps.
