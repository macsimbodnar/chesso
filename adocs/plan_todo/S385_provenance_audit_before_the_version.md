id:         S385
goal:       before the version is cut, every file the tree tracks is traced to this project or to a named third party with its licence, on a table a clean-context reviewer writes, and every gap it finds becomes a step or a recorded decision
accepts:    (1) `adocs/data/S385_provenance.py`, standard-library Python, reads `git ls-files` at a commit it prints and writes `adocs/data/S385_provenance.tsv`: one row per tracked file, or a directory rule that covers files with the rule stated and every file it covers listed by the script; each row names an origin -- written here, generated here by a named script or run, or a third party by name, version, source and licence -- and the decision or record that admits it; the script exits non-zero when a tracked file matches no row or a row matches no file, and that refusal is seen once on a planted tree; (2) these subjects are read by hand and each has its own row, never a rule: `tests/doctest` (the submodule's commit and licence), `tests/third_party/nlohmann` against its own `THIRD_PARTY.md` and the sha256 that file states, `UCI.txt` (the 2006 protocol text: its author, its terms as the file or its source states them, and whether those terms let it sit in an MIT tree), `books/8moves_v3.pgn` (CC0-1.0 as `MANUAL.md` states, traced to its source), the perft and position sets under `tests/assets/` (`talkchess_perft.json` among them), the CCRL list extracts under `adocs/data/` (`S152_ccrl_windows_2026-11-28.tsv`, `S264_ccrl_blitz_band_2026-10-12.tsv`, `S375_ccrl_window_2026-11-28.tsv` and the `rating_*_ccrl_blitz.md` files), `.vscode/`, and `LICENSE`'s holder; (3) every comment in `src/`, `tools/` and `tests/` that names an outside source (a URL, "adapted from", "taken from", another engine by name) is listed by a `git grep` whose command is in this file, and each is read against the COPYING rule: an idea or a published description used (allowed, DEC-014, DEC-221) or text, code or a table taken (a finding); (4) the evaluation constants' lineage: `src/eval_tables.hpp` and the weights in `src/evaluation.cpp` traced to this project's fits and corpora (DEC-105, the tuner's provenance stamp, the fits' records), and no published table a seed (DEC-084 as amended by DEC-105); (5) the reading is a clean-context subagent's, given the commit, this file and the COPYING rule and nothing else; its findings are written in this file, each becoming a step or a recorded decision before S392 starts; nothing is removed, rewritten or relicensed by this step; (6) re-run at the release commit S392 names: a file added or changed since (1)'s commit has a row and the script exits 0
touches:    adocs/data/S385_provenance.py (new), adocs/data/S385_provenance.tsv (new), adocs/plan_todo/S385_provenance_audit_before_the_version.md
excludes:   removing, rewriting or relicensing any file; any `src/` change; reading another engine's source to compare against (DEC-104); deciding whether a third party's terms are adequate, which is the owner's -- the table records what each states, and a doubtful one is a question in DEC-265's form; registering the script in the suite, which would make every later commit that adds a file answer to it and is a decision of its own
decisions:  DEC-014, DEC-016, DEC-084, DEC-104, DEC-105, DEC-221, DEC-265, DEC-392, DEC-394
closes:
paused_by:
author:
done:

## Why

The COPYING rule covers the whole tree, and the version is the first time the tree leaves the project as a named
thing. No decision covers `tests/doctest`, `tests/third_party/nlohmann` or `UCI.txt` (found by the close-out's triage
of 2026-12-02 and by `status.md` of 2026-12-03); the book's licence is stated in `MANUAL.md` and nowhere checked; the
list extracts under `adocs/data/` are another site's data kept as evidence. The audit states what each is and who
admits it, so that the release notes' provenance sentence (S390) is a reading and not a belief.

## Order and price

First of the release's steps, because a finding may need a step or the owner's word before the cut, and it needs no
machine: agent work only. Its re-run (6) is seconds at the release commit.
