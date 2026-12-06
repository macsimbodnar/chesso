id:         S359
goal:       `tools/gate.sh` refuses the commit after a verdict until `plan.md`'s standing and cost sections are stamped at the ledger that verdict moved
accepts:    (1) `tools/ledger.py --rev <commit>` prints the ledger as at that commit, reading `git log` from it and `adocs/data/ledger_seed.tsv` and `tools/ledger_overrides.tsv` as they stand there, and at HEAD prints byte for byte what the plain run prints; `tests/test_ledger.py` holds both; (2) "Where chesso stands" and "What this costs" each carry one stamp, "from the ledger at <n> rows, the last <run> (`<sha>`)", and a malformed or missing stamp is refused by name; (3) a fourth gate rule, beside DEC-140's, DEC-220's and DEC-235's, runs `ledger.py --rev` at the parent -- `HEAD` under `--message`, `<ref>^` under `tools/gate.sh <ref>` -- and refuses when either stamp names fewer rows than that ledger prints or when the table and figures paragraph under "The ledger" differ from its output; the commit that records a verdict passes; (4) the rule binds from a fixed commit on, in DEC-140's form, and `tools/gate.sh <ref>` on a commit before it is not refused for want of a stamp; (5) `tests/test_gate_script.sh` links `python3` into its stub `PATH` and copies the ledger, the seed and the overrides into its sandbox, with six cases each red on the gate as it stands: a stamp one row behind (refused, naming the section), the recording commit (passes), a matching stamp (passes), a hand-edited ledger row (refused), a commit before the start (passes), `<ref>` mode against a HEAD with more rows (judged at `<ref>^`); (6) `DEV_MANUAL.md`'s gate section says what the rule covers -- the figures the ledger moves -- and what it does not: a gauntlet, a drift point, a 32+0.32 reading, an Open-order decision, a step file's price, and a stamp bumped without a re-derivation; both gated builds green
touches:    tools/gate.sh, tools/ledger.py, tests/test_gate_script.sh, tests/test_ledger.py, tests/CMakeLists.txt (the second entry, the coordinator's ruling on the fast check, 2026-12-06), adocs/plan.md (the two stamps), DEV_MANUAL.md
excludes:   any change to the ledger's rows or to what a verdict commit carries (DEC-220); the readings no ledger row records, which stay with the step that takes them and with the fast check; S350's own fix, which this step is written after
decisions:  DEC-136, DEC-140, DEC-220, DEC-235, DEC-375, DEC-171
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, 2026-12-05, briefed by the coordinator
done:       2026-12-06 -- the suite green in both builds (79/79 each under `unshare`, none skipped, format check silent, run again after the second fast check; `test_gate_script`, cases 1 to 43, 20.2 to 29.3 s and `test_gate_standing`, cases 44 to 56, 13.1 to 15.1 s of their 60 s limit near idle under `ctest`); accept (1): `tools/ledger.py --rev <commit>` reads `git log <commit>` and the seed and override file out of that commit's tree (`git cat-file blob`), `--rev HEAD` byte for byte the plain run in all six modes on the real repository, a name that is no commit and a tree lacking a file refused by name; `tests/test_ledger.py`'s `LedgerAtRevision` red first (7 failures, all its own), and with the fast check's `LedgerOfThePendingCommit` (10 of 11 red on the first round's script, and the second fast check's four: the `#` refusal red on v2's script, the line-of-blanks case red on its Q07) 81 OK; accept (2): `--stamp` prints "from the ledger at <n> rows, the last <run> (`<sha7>`)", and `plan.md` is unchanged, both sections already carrying "from the ledger at 68 rows, the last S369 (`b5948dd`)"; accept (3): the fourth rule in `tools/gate.sh`, before the suite, at `HEAD` under `--message` and `<ref>^` by ref, each section's one stamp equal to the ledger's (behind refused as behind; ahead, another run or another commit as not the ledger's; missing, doubled and malformed by name) and the table and figures equal to `--rev`'s output, the refusal naming `--rev <parent>`, every problem in one `GATE-FAILED`; and the ledger the commit itself leaves must print -- `tools/ledger.py --pending <message file>` (index files, the message's block, nothing written) under `--message`, `--rev <ref>` by ref -- so an override row closing no verdict or a verdict subject naming no step is refused in the commit that brings it, in ledger.py's words (the fast check's F1); a line of blanks ends the pending subject as it ends git's `%s` (G1), and a block under a first paragraph holding a `#`-led line is refused, since `commit.cleanup=strip` and `-e` drop that line where `git commit -F` keeps it (G2); accept (4): from `d6eaeb0` in DEC-140's form, the start a golden of case 50 (one commit, an ancestor of HEAD, DEC-394's subject) and printed whole when not bound; the ten commits `d6eaeb0` to `83d4637` passing by ref in a scratch clone, suite stubbed, `162777c` and four older commits not bound and passing, all five refused with the start removed; the first round's sweep found the heading lookup failing on the real `plan.md` under pipefail and it was fixed with here-strings; a start naming no commit still reads as not bound, since refusing it fails 102 assertions over 33 of cases 1 to 43 and the audit test's 1 and 3 (F2, not done); accept (5): cases 44 to 56, in their own ctest entry, red first on `08afa89`'s gate (48 failures, all theirs) and 10 on the first round's gate (48, 51, 52, 53, 55, 56), `ok` after, no assertion of cases 1 to 43 changed and those cases `ok` on `08afa89`'s gate, `tests/test_audit_gate_script.sh` untouched and `ok`; 132 of 132 mutants killed (`adocs/data/S359_script_mutants.py`: S350's 57 unchanged, every S350 row still red on its cases, G58 to G102 over the gate, 30 over `ledger.py`; `S359_script_mutants.txt`); the ordinary path, `--message` by both gates in one scratch clone: cmake/ctest calls byte-identical and exits equal, the output one line longer (`Standing checked: ...`), about 0.26 s added (three `ledger.py` runs of 85 to 87 ms), on a documents-only, a `Bench:`, a `No functional change` and S126's prepared landing commit; S126's life on planted commits: (i) its recording commit passes, (ii) the documents-only commit after it refused naming both sections and the table, (iii) passes once the table is regenerated and both stamps read 69 rows and S126's commit, (iv) stamps at 69 over the table at 68 and the reverse each refused, (v) a staged override row closing no verdict and (vi) S126's block under a subject naming no step each refused before the suite, nothing called, where `08afa89`'s gate passes both; a garbled verdict costs two commits after it (case 53), one being possible only by a rule other than accept (3)'s; accept (6): `DEV_MANUAL.md`'s gate section and ledger section (`--rev`, `--stamp`, `--pending`); `MANUAL.md` checked, unchanged (the UCI surface is untouched); `adocs/data/README.md` rows for the two data files; `plan_prose_check.py` in its five modes and the bare run, and `tests/test_plan_citations.py`, green on the closed file; no second tier owed (no `make_move`, generator or search change); `src/` unchanged; `tests/CMakeLists.txt`'s stale comment above `test_ledger` corrected, so the S401 the first round proposed is not needed

## Why

S346's accept (4), 2026-12-01. `2026-09-04_plan_review-F03` and `-F04` and `2026-12-01_plan_adversarial-F10` are one
class: a figure in `plan.md` derived by hand from a generated one, with nothing that fails when the generated one
moves. DEC-136 says the standing and the cost are re-derived in the completing commit of every step that lands a
verdict; nothing checked it, and the cost section stood unmoved through 23 verdicts. S346's fast check found the
first form of this proposal unworkable against the tools as they are, and the four constraints it named are
written into the accepts: the ledger at a revision, a start point, the rule's stated reach, and the test's sandbox.
Filler under DEC-171. It lands after S350, which fixes the gate's own `<ref>` mode.

## Work

Done 2026-12-05 to 06 in the worktree `/home/max/ws/chesso-s359` (branch `s359`, at `08afa89`). Every command and its
output verbatim: `.tuning/coord/S359/S359_checks.txt` in the main tree, and `S359_v2_checks.txt` beside it for the
fast check's round. "The gate as it stands" below is `git show 08afa89:tools/gate.sh`. `src/` is untouched.

**`plan.md` is unchanged.** At `08afa89` both sections already carry the stamp in accept (2)'s form, "from the
ledger at 68 rows, the last S369 (`b5948dd`)", and `python3 tools/ledger.py --stamp` prints exactly that line;
the table and figures paragraph under "The ledger" are byte for byte `python3 tools/ledger.py`'s output.

**Accept (1): `tools/ledger.py --rev <commit>`.** The commit is resolved with `git rev-parse --verify -q
<commit>^{commit}`; the rows are `git log <commit> --` and the seed and override file read with `git cat-file
blob <commit>:<path>` (`resolve_commit`, `commit_file`, `read_at`). `read_seed` and `read_overrides` split into a
file reader and `parse_seed`/`parse_overrides` over lines, so both paths share one parser and the plain run's
messages are unchanged. Refused, by name: a name that is no commit (`--rev [<name>] names no commit in this
repository`), a commit whose tree lacks a file it reads (`--rev <sha7>: the commit's tree holds no <path>, ...`;
the override file arrived with S334, `93d461a`, which `--rev` reads at 64 rows, and its parent is refused),
`--rev` without a commit or given twice. `--stamp` (accept (2)) prints `from the ledger at <n> rows, the last
<run> (`<sha7>`)` from the last row (`render_stamp`) and refuses a last row with no commit, a seed row's.
`tests/test_ledger.py`'s new `LedgerAtRevision` builds a throwaway repository of five commits (the seed alone, the
override header, a verdict with a garbled subject, a second verdict, the override row correcting the first) and
holds: each commit's ledger, `--rev HEAD` byte for byte the plain run in all six modes, the files read as
committed and not from the working tree, the two refusals, and the stamp. Red first on the script as it stood: 7
failures, every one in the new class; then 66 tests OK. On the real repository `--rev HEAD` equals the plain run
byte for byte in every mode (`cmp`).

**Accept (2) and (3): the fourth gate rule** (`tools/gate.sh`, "THE FOURTH RULE, DEC-136 and S359"), after the S350
tree check and before the suite. Bound when `git merge-base --is-ancestor <start> <tip>` holds, tip `HEAD` with
`--message` and `<ref>` by ref; the parent is `HEAD` or `<ref>^`; `plan.md` is read from the tree under test (`git
cat-file blob :adocs/plan.md` or `<ref>:adocs/plan.md`). Two runs of `python3 tools/ledger.py --rev <parent>`, plain
and `--stamp`. Each section, to its next heading of any level, joined across line breaks, must hold exactly one
`from the ledger at`, matching `re_stamp` (a count from 1 with no leading zero, a run as the subject rule reads one,
seven hex digits in backticks), and equal the ledger's stamp; a count below the ledger's is refused as behind, any
other difference as not the ledger's. The lines under `### The ledger: ` from `| run | what it measured |` to `**The
ledger holds ` must equal the plain output. All problems are joined in one `GATE-FAILED: plan.md is not at the
ledger at <parent>, "<stamp>" (DEC-136, S359); ...`; a pass prints `Standing checked: ...`, an unbound commit
`Standing not checked: <tip> is not <standing_start> or a descendant of it, where S359's rule starts`, the value
printed whole since the fast check (F2, below).

**Accept (4): from `d6eaeb0` on.** `d6eaeb0` ("Restructure the plan for the close of phase one", DEC-394) is the
first commit carrying both stamps in this form at its parent's ledger; its parent `162777c` carries "from the
ledger at 67 rows, the last S124's F1 (`012e2f1`)" in "Where chesso stands", not the form, and no block commit lies
between `d6eaeb0` and `08afa89`. By ref, in a scratch clone, each commit checked out detached with the new
`tools/gate.sh` and `tools/ledger.py` laid over it and marked assume-unchanged (so S350's tree check reads the
checkout as the ref's: the index-flag blind spot S400 owns, used here on purpose for those files and a stubbed
`clang-format.sh` only), `cmake` and `ctest` stubbed on `PATH` and `build/src/chesso` printing the nearest
ancestor's `Bench:` total: all nine commits from `d6eaeb0` to `08afa89` `Standing checked` at their parent's 68
rows and `GATE-DONE 4586026`; `b5948dd` (S369's verdict, its block checked), `631bd6a`, `19bc864`, `00433ae` and
`162777c` `Standing not checked` and `GATE-DONE`; the same five by G59 (the rule bound with no start) each refused.

**What the sweep found, fixed before the close.** Its first run refused all nine with "plan.md has no ... section"
for all three: the headings were looked up with `printf '%s\n' "$standing_plan" | grep -q`, and under `pipefail`
grep's exit on its first match leaves printf with SIGPIPE on the rest of a 60605-byte file, so the pipeline read
as no match, while the test's small `plan.md` was written whole first and passed. Both lookups are here-strings
now; the test's `plan.md` is padded with 2000 lines past a pipe's size, under which the unfixed lookup read 26
failures across cases 44 to 49; G89 and G90 put the pipe back and die.

**Accept (5): cases 44 to 49 of `tests/test_gate_script.sh`**, in a sixth scratch repository holding copies of
`tools/ledger.py` and the seed, the override file's header only (the real rows key commits the sandbox does not
hold), with `python3` linked into the stub `PATH`, and the sandbox gate's `standing_start` replaced by the
sandbox's own start commit S0 (the precondition asserted). History R0, V1 (a verdict, S990), S0 (stamped at V1).
48: V1 by ref not bound, S0 by ref judged at `S0^`. 45: V2 (S991) staged on S0 passes with its block checked, and
by ref at `V2^`. 44: the commit after V2 with `plan.md` untouched refused naming both sections and the table, and
twelve bent rows each refused naming its section alone -- behind in each section, no stamp in each, three
malformed (no backticks, a leading zero, eight hex digits), two stamps, ahead, another run, another commit, a
section renamed -- plus `plan.md` gone from the index and a ledger that does not print (an unparsable block on a
side branch). 46: both sections and the table re-derived pass the whole chain; a stale `plan.md` unstaged over a
right staged one is read as the staged one, a stale one staged under a right working tree refused before the
suite; committed, by ref at its parent. 47: a row's games edited, the figures edited, a row dropped, a row
duplicated, each refused naming "The ledger" alone with both counts, and the section renamed. 49: an empty commit T
recording S992 on a side branch from V2 with V2's tree; `tools/gate.sh V2` with HEAD at T, two rows past it,
passes at `V2^`, and T refused at `T^`. On the gate as it stood the first round's file read 31 failures, every
one in cases 44 to 49 (with the precondition on `standing_start`, absent there) and none in 1 to 43; on the new
gate `ok`. No assertion of cases 1 to 43 changed; `tests/test_audit_gate_script.sh` is untouched and `ok`. Cases 50
to 56 came with the fast check (below).

**Mutants.** The first round's set was 90, S350's 57 and G58 to G90, all killed; the set at the close is below,
under the fast check's round.

**The ordinary path, `--message` on the staged tree.** Both gates in one scratch clone of `08afa89` with S359's
diff committed on it, the gate as it stands run as an assume-unchanged copy over the same index, `cmake` and
`ctest` shims logging their argv, `clang-format.sh` real (`CLANG_FORMAT_MAJOR=22`), bench a stub printing the
case's total. On a documents-only commit, a `Bench: 4586026` commit and a `No functional change` commit, each over
the same staged tree for both, and on S126's prepared landing (below): exit statuses equal, the cmake/ctest call
logs byte-identical (5 lines), and the whole output identical but for one added first line, `Standing checked:
"Where chesso stands", "What this costs" and "The ledger" are at the ledger at HEAD, "from the ledger at 68 rows,
the last S369 (`b5948dd`)"`. Re-run at the close on the final diff, the same. Cost: three `ledger.py` runs,
about 0.26 s (`hyperfine -N`, 86.7, 86.4 and 85.3 ms against the plain run's 82.0).

**S126's landing, the rule's life.** In the same clone, `S126_landing.diff`, `S126_option_a3.diff` and
`S126_flat_scope.diff` applied in that order with `git apply --3way --index`. The first conflicts in
`DEV_MANUAL.md`'s goldens table on a pure `08afa89` too, not on S359's text: it predates S350's row for case 43;
resolved as S126's four rewritten rows followed by S350's row. Message `S126_commit_msg_a3.txt` as prepared, its
four placeholders in place, bench stub 4299093. (i) The recording commit passes under `--message`, `Standing
checked` at 68 rows, `SPRT block checked: cand 162777c+7e7549ac4688 vs ref 162777c`, `GATE-DONE 4299093`, and by
ref at `V^` once committed; the ledger at it reads "from the ledger at 69 rows, the last S126 (`<V>`)". (ii) A
documents-only commit after it, `plan.md` untouched: refused before the suite, nothing called, naming both sections
behind at 68 against 69 with the stamp each owes and the table at 68 rows against 69. (iv) Both stamps moved to 69
with the table at 68: refused for the table alone; the table regenerated with both stamps at 68: refused for both
sections alone. (iii) Table regenerated and both stamps at 69 naming S126's run and commit: passes, `GATE-DONE
4299093 (no src/ change, no signature owed)`; committed, the next documents-only commit passes, and by ref the
re-derived commit passes at its parent's 69 rows.

**The fast check's round, 2026-12-06.** The independent fast check (`.tuning/coord/S359/S359_review.md` in the
main tree) read "fit to commit" and found four gaps; the coordinator ruled all four fixed here before the landing.
"The first round's gate" below is the gate S359 first handed back.

- **F1, a bad ledger input committed past its own gate blocked every later commit.** Held to its parent alone, an
  override row whose 40-hex sha closes no verdict, or a verdict whose subject names no step, passed its own gate,
  and every commit after it was refused, the one removing it among them. `tools/ledger.py --pending <message
  file>` now prints the ledger the commit about to be made leaves: `git log` from HEAD, the seed and the override
  file read from the index (`git cat-file blob :<path>`), and the row the message's block adds, read as `git
  commit -F` records it (`pending_row`: leading blank lines dropped, the subject git's `%s`), its `+<hex>` diff
  looked for in the index (`diff_in_index`); a message with no block adds no row, a block carried again none;
  nothing is written into the repository (no `commit-tree`, no `hash-object -w`; a test holds the object store
  and the index byte for byte). The gate runs it under `--message`, and `--rev <ref>` by ref, after the parent's
  ledger has printed and before the suite; the refusal reads `the ledger this commit leaves does not print, so
  it is refused before the suite, as every commit after it would be (S359): tools/ledger.py --pending <file>
  says [ledger.py: ...]`. Cases 51 (the row, staged and by ref) and 52 (the subject, staged and by ref, and its
  twin naming its step, passing both ways) were red on the first round's gate, 4 failures, and pass; 11 new
  `test_ledger` cases (`LedgerOfThePendingCommit`), 10 red on the first round's script, then 77 OK. On S126's
  landing in the scratch clone (below), the same two inputs: refused before the suite, nothing called, where the
  gate at `08afa89` passes both after the suite. The ordinary path: three `ledger.py` runs, about 0.26 s
  (`hyperfine -N`, 86.7, 86.4 and 85.3 ms against the plain run's 82.0), calls
  and exits identical on the four messages. **The garbled verdict's sequence**, re-checked as case 53: V passes;
  C, the row with `plan.md` at `--rev HEAD`, passes staged and by ref, the plain run's table refused naming
  `--rev HEAD`; C+1 refused until the table is at `--rev HEAD` again, then passes. Two commits after the
  verdict, as the reviewer measured; one would need `plan.md` held to the parent's history with the commit's own
  files, which weakens nothing I can find but is not accept (3)'s "at the parent", so it stands at two
  (DEV_MANUAL.md says so).
- **F2, the production start untested and failing open.** Case 50 reads `standing_start` from the gate under test
  and holds it to this repository -- the full sha of one commit, an ancestor of HEAD, its subject the golden
  "Restructure the plan for the close of phase one (DEC-394)", re-derived by `git log -1 --format=%s` -- and kills
  the reviewer's R01 and R02 (G100, G101). `Standing not checked` prints the value tested, whole (case 48 re-pinned
  to it, case 55 reads it). Not done: a start naming no commit as a refusal. A gate refusing on `merge-base`'s exit
  128 fails 102 assertions over 33 of cases 1 to 43 and `test_audit_gate_script`'s cases 1 and 3, whose six gate
  copies (five in `tests/test_gate_script.sh`, one in the audit test) hold no such commit; making them pass edits
  their setup, which "new test cases only" does not allow. Measured on a scratch copy of the gate.
- **F3, the remedy named the plain run.** The table's refusal ends `run python3 tools/ledger.py --rev <parent>
  and replace both, whole`, the parent as the gate names it; `DEV_MANUAL.md`'s "What it does to a verdict" and the
  landing commands use `--rev HEAD` and `--rev HEAD --stamp`. Cases 53 and 56 read it; no case 44 to 49 pinned the
  old words.
- **F4, two by-ref gaps.** Case 54: C1 by ref with HEAD detached at V2 and the checkout read to C1's tree, passing
  at `C1^` (R08, G98, killed). Case 55: V1 by ref with HEAD at C1 and the checkout V1's, not bound (R06, G99,
  killed).
- **R14, the header line uncompared.** Case 56: a seventh column on the header, past the two cells the range starts
  on, refused staged and by ref (G102, killed).
- **The 60 s limit.** `tests/test_gate_script.sh` takes a part, `all`, `base` or `standing`: cases 1 to 43 wrapped
  in `if` blocks with no line of them changed, the three helpers cases 44 on borrow left outside. `test_gate_script`
  passes `base` and runs cases 1 to 43 as before S359; `test_gate_standing`, new, passes `standing`. Near idle
  (load 0.7 to 1.5) under `ctest`, four runs over the two builds: `test_gate_script` 20.2 to 29.3 s,
  `test_gate_standing` 13.1 to 15.1 s, of 60; `08afa89`'s file on its gate, by hand, 25.1 and 29.1 s. In the gated
  runs, under S373's niced load, 13.4 and 16.0 s and 10.7 and 10.9 s: here near idle is the slower.
- **Two verdicts in a row** (recorded, nothing to fix): `DEV_MANUAL.md` says the second carries the first's
  re-derivation (case 49's T).
- **The CMake comment** above `test_ledger` is corrected (81 cases since the second round, 4 to 10 s, git in
  throwaway repositories), as ruled, and `tests/test_ledger.py`'s docstring with it; S401 is not needed.

**The second fast check's round, 2026-12-06.** The second fast check (`.tuning/coord/S359/S359_review2.md` in the main
tree) read "fit to commit", with two points the coordinator ruled done before the landing; its G3 and G4 needed
nothing but a sentence for G4.

- **G1, a test gap whose mutant brought F1's deadlock back.** Its Q07, `.rstrip()` dropped in `pending_row`, survived
  both tests: a line holding only blanks no longer ended the subject, while git's `%s` ends it there, so a verdict
  naming its step only after such a line passed `--pending` and failed in every commit after it. The code was
  right. `test_a_line_of_blanks_ends_the_subject_as_it_does_for_git` refuses that message under `--pending` and
  holds the refusal equal, exit, stdout and stderr, to `--rev HEAD`'s after a real `git commit -F`, the same
  message without the line passing first. Red on Q07 (L28 here, 1 failure in 81), green on the real code; Q07
  survives v2's 77, as the reviewer saw.
- **G2, `--pending` assumed git's default cleanup.** Tried in a scratch repository, git 2.43.0: under `-F`,
  `commit.cleanup` unset, `whitespace`, `scissors`, `default` and `verbatim` keep a line led by `#` and give `%s`
  the same subject; `strip`, `--cleanup=strip` and `-e` drop it (and `-t` with the template unedited aborts).
  `pending_row` now refuses a message carrying a block whose first paragraph holds a line led by `#`, saying it
  stays in the subject only under git's default cleanup for `git commit -F` and that the run id would depend on
  how the commit is made. Three cases: the refusal, its precondition shown first (the default `-F` commit's
  `%s` names the step and its ledger prints, the `commit.cleanup=strip` commit's does neither), red on v2's script;
  the twin, a `#` line in the body, passing and equal to `--rev HEAD` after `git commit -F` and after
  `git -c commit.cleanup=strip commit -F`, the line kept by the one and dropped by the other; and a `#` line in a
  message with no block, not refused. **The gate's refusal of a `commit.cleanup` value was not added**: with
  that refusal in `pending_row`, `strip` and the default give every message `--pending` accepts the same subject
  and the same block (`parse_block` skips a `#`-led line, and `strip` differs from `whitespace` only in removing
  those, git's own documentation says), so a config check would
  refuse safe commits and still not see `-e` or `--cleanup` on the command line. `DEV_MANUAL.md` says in one
  sentence how a verdict's message is committed and which `commit.cleanup` values keep the `#` lines.
- **G4:** `DEV_MANUAL.md`'s F1 bullet now says a bad input committed with the gate bypassed is refused by name by
  ref and needs a change to `tools/ledger.py` or the gate to get out.

**Mutants at the close: 132 of 132 killed.** `adocs/data/S359_script_mutants.py` writes S350's 57 (from S350's file,
every anchor unique), S359's G58 to G102 over `tools/gate.sh`, and L01 to L32 over `tools/ledger.py` (the reviewer's
L01 to L13 re-cut under their numbers, L10 and L12, equivalent, left out; L14 to L27 over `--pending`; L28 to L32
from the second fast check, L28 its Q07; L19 re-anchored on `subject = " ".join(first)`, its cut unchanged); `--run`
runs each gate cut against `tests/test_gate_script.sh`, every part, and `tests/test_audit_gate_script.sh`, each
ledger cut in a `git clone --shared` of the repository against `tests/test_ledger.py` and the `standing` part, and
writes `adocs/data/S359_script_mutants.txt` whole, holding every S350 row to the cases S350's table names. In 12
minutes at six jobs. G59, the rule bound with no start, red on 33 of cases 1 to 43, on 48 and 55, and on the
audit test's 1 and 3; G100 and G101 on case 50 alone, G98 on 54, G99 on 55, G102 on 56, G91 to G95 on 51 and 52;
L28 to L32 each on the case written for it, L28 on the line-of-blanks case alone; every ledger cut red in
`tests/test_ledger.py`, eleven of them in the `standing` part as well. Run again whole for the second round,
02:11 to 02:23, 132 written and 132 killed.

**The sweep at the close.** The final gate and script by ref over `d6eaeb0..08afa89` and `83d4637` (the one commit
between `08afa89` and main's HEAD), suite stubbed as above: all ten `Standing checked` at their parent's 68 rows,
their own ledger printing, `GATE-DONE 4586026`; `b5948dd`, `631bd6a`, `19bc864`, `00433ae` and `162777c` not bound
and `GATE-DONE`, the line naming the start whole; G59 refuses all five; G100 on `08afa89` reads `Standing not
checked` naming `...b5a0fc`, the fail-open case 50 now catches.

**Accept (6) and the documents.** `DEV_MANUAL.md`: the gate section's order of checks, the fourth rule (what it
reads, the refusals, the commit's own ledger, what a verdict and a garbled verdict cost, two verdicts in a row,
what it cannot hold -- a gauntlet, the drift point, a 32+0.32 reading, an Open-order decision, a step file's price,
a stamp moved without re-derivation -- the start, its golden and its sweep, the here-string), the cases, the two
ctest entries, the mutant procedure and the timings; the ledger section's `--rev`, `--stamp` and `--pending`. Each
flag statement traced to `main`, `resolve_commit`, `commit_file`, `read_at`, `staged_file`, `pending_row`,
`read_pending` and `render_stamp`. `MANUAL.md` checked, unchanged: the UCI surface is untouched.
`adocs/data/README.md` has rows for the two data files.

**The gate.** Both gated builds 79/79 each inside `unshare --user --map-current-user --pid --fork --mount-proc`,
none skipped, the format check silent, exit 0, 01:27 to 01:39 on 2026-12-06 (the command in `AGENTS.md`'s TESTS
rule). `test_gate_script` 13.38 and 16.00 s, `test_gate_standing` 10.72 and 10.94 s, `test_audit_gate_script` 2.28
and 2.10 s, `test_ledger` 9.90 and 7.96 s. By hand: `tests/test_ledger.py` 77 OK; `tests/test_gate_script.sh` `ok`
in each part and as `all`, and an unknown part refused, exit 1; `tests/test_audit_gate_script.sh` `ok`; the base part
on `08afa89`'s gate `ok`. No second tier owed: no `make_move`, generator or search change. `src/` unchanged. The
diff applies with `git apply --check --3way --index` on a clean clone at `83d4637`. Again after the second round,
since its comment fix touched `tests/CMakeLists.txt`: both builds 79/79 each under `unshare`, none skipped, the
format check silent, exit 0, 02:24 to 02:35, `test_gate_script` 10.66 and 10.86 s, `test_gate_standing` 10.85 and
10.34 s, `test_ledger` 9.14 and 8.69 s, at load 5 to 8 beside another step's niced run; by hand
`tests/test_ledger.py` 81 OK, both parts and the audit test `ok`.
