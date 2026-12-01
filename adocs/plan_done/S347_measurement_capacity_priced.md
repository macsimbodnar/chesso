id:         S347
goal:       the owner can rule on measurement capacity from priced options, and every schedule on the plan is stated at the rate the record shows
accepts:    (1) the machine-hours actually used, by day, since 2026-10-08: the ledger's verdict hours from `git log`, and the hours the ledger does not hold -- lanes, datagen, fits, screens, A/As, readings -- totalled from their consoles' own start and end stamps where those survive, with what could not be recovered said; (2) a place the ledger or a file beside it records non-verdict machine runs from now on, proposed with its form, so the total can be audited; (3) the options for the owner in DEC-265's form, each priced: the workstation left on overnight or around the clock (what the record says it bought on the days it was on; power and noise are the owner's to weigh); rented cores (what `fastchess.sh` and `rating.sh` need to run elsewhere, DEC-143's A/A on any new machine, a price range from published rates fetched on the day with their date, and what a second machine does to DEC-195's regime and to the drift series); the MacBook for what it can carry (DEC-111's record); and keeping things as they are; (4) the plan's remaining order restated in calendar days at the observed rate and at 18 hours a day; (5) no option is taken: the ruling is the owner's
touches:    adocs/data/, adocs/plan.md, adocs/status.md
excludes:   buying, renting or configuring anything; any harness change; DEC-362's resume rule, which stands
decisions:  DEC-143, DEC-155, DEC-195, DEC-362, DEC-363, DEC-265, DEC-048, DEC-111
closes:     2026-12-01_plan_adversarial-F09
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
done:       2026-12-01 -- accepts (1)-(5) hold; the step completes at landing. (1) `adocs/data/S347_machine_hours.txt` by `adocs/data/S347_machine_hours.py`, re-run at the fast check and differing from the morning's only in the worktree list, the two S124 segment labels and the nights-and-days counts (11 verdicts by day, two DEC-362 stops counted apart); (2) section (2), proposed, not built; (3) section (3) in DEC-265's form, the rented prices list prices read 2026-12-01 with their sources, to be re-read before any spending, a phase-two `{0, 2}` verdict priced at $66 to $86 on demand and EUR 34 to 36 on CCX beside the phase-one slow verdict's $4.3 to $5.6, the recommended action unchanged and its reason corrected; (4) section (4) restated after S267 (10 h 45 m of runs against 8.5 h priced): S126, S152, S127 at 30.6 / 61.8 / 94.9 h, 5.2 / 10.5 / 16.1 days at 5.90 h a day and 1.7 / 3.4 / 5.3 at 18, and `plan.md`'s sentences handed to the coordinator in the fast-check section; (5) no option taken. The fast check's five items fixed in place. `tools/plan_prose_check.py` `--citations`, `--touches` and `--prose` flag nothing; `DEV_MANUAL.md` and `MANUAL.md` checked, no change (no command, flag or output changed); nothing built, played or fetched

## Why

`2026-12-01_plan_adversarial-F09`: the cost section assumes 18 machine-hours a day; the ledger shows 3.0 verdict
hours a day over the 36 days after the rewrite, then 18 days with no game. AGENTS.md and `specs.md` both call
measurement capacity the binding constraint on the plan, and no step, reserve entry or decision proposes adding
any. The coordinator put the short form of the question to the owner on 2026-12-01; this step prices it.

## Shape

One Opus subagent, agent-only, documents only; a web lookup of published rental rates is allowed and carries
nothing that identifies the project or its owner.

## 2026-12-01: the hours as used, and capacity priced (the implementer)

Documents only. Nothing was built or played; the reading ran beside S267's gauntlet under `nice -n 19`, reading
`git log`, file times, the first and last 64 KB of consoles and logs, and the journal; no PGN was read. Nothing here
is a chess judgement. Every price is a published list price read on 2026-12-01 from the source named beside it, to be
re-read before any money is spent, and every power figure an estimate; both are marked.

### (1) Machine hours as used, by day

`adocs/data/S347_machine_hours.txt`, written by `adocs/data/S347_machine_hours.py` (stdlib; imports
`tools/ledger.py` `read_commits` for the verdicts). Window 2026-10-08 00:00 to 2026-12-01 02:52, the stamp of S267's
gauntlet, whose runs are S267's and S346's. A class's hours are the union of its intervals, so two records of one run
never count twice; `busy` is the union of all.

| class | hours | how read | estimated | lost |
|---|---|---|---|---|
| verdict | 114 h 50 m, 24 verdicts in 26 segments | `Wall \|` from `git log`; start from the run directory each committed log names; S124's parts A and B from their `_segments.txt` | none | none |
| lane | 10 h 46 m | S261's lane, 8 h 54 m, from its stamped directory | S124's P1, 1 h 53 m, from its step file (worktree removed) | none known |
| datagen | 36 h 14 m | S082 part 1 11 h 23 m (end from the pool files: the power cut), top-up 2 h 20 m, merge and split 36 m; S122's corpus 19 h 58 m, sample 1 h 34 m; S331's measurement 20 m | none | none known |
| screen | 30 h 08 m | pid or the step directory's `corpus.txt` to the console; S122's margin runs (1 h 56 m), its void screen (5 h 49 m) and S124's screen (5 h 25 m) by file-time spans, which undercount by the time before a session's first write | S136's apply start, 9 m | none known |
| timing | 13 h 40 m | the cost consoles' own `started` lines, or pids; S270, S273 and S263's timings by pid | none | S118's timing (DEC-332's verdict), S119's tiers, S124's cost runs, the rest of S268 to S274's: their consoles are under no live `.tuning/` |
| reading | 9 h 15 m | S261's drift point and 32+0.32 reading, S099's 32+0.32 estimate, the drift point at S118's landing: stamped directories | none | none known |
| aa | 0 h 56 m | S272's and S124's A/As | none | none known |
| void | 3 h 02 m | S136's voided SPRT (3 h 02 m of games, DEC-323); S111's empty first launch; S261's aborted drift point | none | none known |
| rating | 0 h 27 m | S264's smoke gauntlet | all of it: 1663 s from its step file, placed at its hand-over files | its console |
| tooling | 21 h 52 m | 91 pid-indexed gates, gate_extra runs, mutation runs and chains; S083's mutation run alone 7 h 50 m | **not in the totals**: 195 gate runs and 26 gate_extra runs left a log with their end marker and no pid file, about 16 h 15 m and 7 h 18 m at the pid-indexed medians (5 m and 16 m) | mutation runs and Tier-2 self-plays with no pid file; builds outside a gate; anything typed by hand |

**Busy, the union: 238 h 45 m; without tooling 219 h 03 m.**

The per-day picture:

- **2026-10-08 to 2026-11-13, 37 days.** Linux was up on 31 of them, 458 h (12.4 h a calendar day); a run on 28.
  Busy 238.1 h, **6.44 h a calendar day**; verdicts 114.2 h, **3.09** (the audit's 3.0); runs without tooling 218.4
  h, **5.90**. **Busy over Linux up: 52 %.** The busiest day was 2026-11-04 (23.5 h, S122's corpus); 2026-10-13, -14,
  -22 and -23 read about 16 h. 2026-10-24 was up 24 h and ran nothing: 37 h from S083's SPRT ending (10-23 21:47) to
  the next launch (10-25 10:40), and 10-25 itself was mostly S083's 7 h 50 m mutation run.
- **2026-11-14 to 2026-11-30, 17 days:** Linux up once, 38 minutes on 11-25. Nothing ran.
- **Over all 54 whole days:** busy 4.41 h a day, without tooling 4.05, verdicts 2.12; Linux up on 32 days.
- **Nights (20:00 to 08:00) and days (08:00 to 20:00), to 11-13:** up 247.5 h at night and 210.8 h by day; busy
  130.8 h and 107.3 h; 12 verdicts ended at night and 11 by day, and the 24th (S124's F1) on 12-01, after the split's
  window; two more day ends were segment stops at shutdown under DEC-362, not verdicts (S124's mop-up segment 1,
  11-12 11:58; F1's segment 1, 11-13 12:08), and the script counts them apart. **The machine was up the whole night
  on 13 of 37 nights; each of those bought 5.8 busy hours (5.6 without tooling), and 8 verdicts ended in them.** It
  was up the whole day half on 8 days, 7.9 busy hours each.
- **Boots:** 23 in the window, read without elevated rights (the user is in group `adm`). Four read the hardware clock
  two hours ahead until time sync and one waited 82 minutes at the boot prompt; the script corrects both. A boot that
  ended without a shutdown reads short (the journal's last entry), so Linux up is a floor: S082's part 1 wrote its
  pool 32 minutes after its boot's last journal entry.

So the 3 h a day is verdicts alone; all runs together were about 6 h a calendar day while the plan was active, and
the machine sat idle for about half of the hours it was up.

### (2) Where non-verdict runs are recorded from now on: proposed, not built

**Form: a `Run |` line in the completing commit, beside DEC-220's block, one line per run:**
`Run | <class> | <start ISO+offset> | <end ISO+offset> | <h> h <m> m | <step> <what> | <out dir> | <marker>`, the
class from the list above.

**Who writes it.** `fastchess.sh` and `rating.sh` append one tab-separated row to `.tuning/runs.tsv` (gitignored,
machine-local) on every exit path, at their terminal marker: they already hold the start, the out directory and the
marker. Everything else -- datagen, fits, screens, costs, lanes, gate_extra, mutation runs -- goes through one launch
wrapper, `tools/run.sh <class> <step> -- <command>`, which replaces the hand-typed `nohup setsid -w nice -n 10 ...`
line, writes the pid, prints the terminal marker (WATCHERS) and appends the row. At each completing commit the
coordinator takes the rows since the last one with `tools/runs.py --pending`, which prints the `Run |` lines and marks
the rows taken; `tools/gate.sh` checks the lines' shape and, on the workstation, refuses a commit while untaken rows
older than it exist; `tools/ledger.py --runs` totals hours by class and day beside the verdicts. This script becomes
the seed for the window before it.

**Why not a tracked tsv appended by the scripts.** `fastchess.sh` judges the candidate's tree as `git add -A` would
commit it: a tracked file written by one run makes the next run's candidate a working tree (`+<hex>`, S256), and a
run in flight would dirty the tree under the coordinator's commit. The commit line also reuses what the ledger
already reads, and a run that never reaches a commit (a void launch) is recorded by the step's own closing commit.

**What it costs.** One filler step: the two scripts' append on every exit path, the wrapper, `tools/runs.py`, the
gate's shape check and `ledger.py --runs`, with tests; about a day of agent time and gates only on the machine. The
two scripts' edits do not change play, which is not a harness change in DEC-143's list (version, book, adjudication,
machine). **Risk:** a launch that bypasses the wrapper is invisible again; the gate's refusal covers forgetting to
copy, not bypassing.

### (3) The options, for the owner (DEC-265)

**Why the question.** F09: the plan's schedules assume 18 machine-hours a day and the record shows about 6 while
active and 4 over the window with the dark stretch. What only the owner can settle: whether the workstation stays on
when the owner is not at it (power, noise, heat, the owner's own use of it), and whether money and an account go to
rented cores. The agents can neither switch the machine on nor rent one.

**(A) The workstation left on overnight, or around the clock.**

- *Changes:* the hours now dark become run hours. Nothing about the measurement changes: same machine, same governor
  record (DEC-195), the drift series and the 32+0.32 readings stay on one series, DEC-363's bins keep their baseline.
- *What the record says it bought:* the 13 nights the machine was up whole gave 5.8 busy hours each and 8 verdicts;
  the 8 whole day halves 7.9 each. Projected, *estimated*: up every night at the record's use of a whole night, about
  **8 h of runs a calendar day** (5.9 now); with a run queued for every night (about 90 % use), about **13**; around
  the clock at the record's use of whole halves about **12**, queued up to about **21**. (From the script's two halves
  lines, without tooling: 37 nights at the whole nights' 5.56 h plus the 92.3 h played by day, over 37 days, is 8.06;
  nights at 10.8 h, 13.3; whole halves 6.49 + 5.56, 12.05; both at 10.8 h, 21.6. The 90 % is an assumption.)
- *What fits a night of 12 h:* every ledger verdict but 6 of 67 (the four 40000-game caps at about 19 h, S238's 15 h
  29 m, S210 F22's 13 h 16 m); S127's lane, about 9 h; a 32+0.32 reading, 3 h 45 m; a family's screen and cost,
  about 4.5 h. **Not in one night:** a run to the cap (19 h) needs DEC-362's resume at the morning stop, or the
  machine on around the clock; a corpus (S122's took 20 h) resumes only by S082's top-up and merge (DEC-296), not by
  DEC-362.
- *Power, an estimate:* at full load 135 to 205 W at the wall, idle 45 to 110 W. Load: CPU package 86 W measured
  under full load (AnandTech's i7-8700K review) to 95 W rated TDP (Intel's specification, via TechPowerUp); the RTX
  5070 Ti idling at 15 to 40 W (owners' forum reports, not a review); board, memory, disk and fans 20 to 40 W (my
  assumption); supply 85 to 90 % efficient. (86 + 15 + 20) / 0.90 = 134 W; (95 + 40 + 40) / 0.85 = 206 W. Idle: (5 +
  15 + 20) / 0.90 = 44 W; (15 + 40 + 40) / 0.85 = 112 W. **A 12-hour night at load: 1.6 to 2.5 kWh; around the clock
  at load: 3.2 to 4.9 kWh a day, 97 to 148 kWh a 30-day month; 0.064 to 0.097 kWh per 1000 games at 8+0.08** (0.474 h
  at 2110 an hour). The price per kWh is the owner's; a plug meter over one night replaces the estimate.
- *Risks:* unattended full load; a power cut or crash at night voids an SPRT (DEC-362 covers only a stop the owner
  commands; S082's pool was cut that way); noise and heat, which are the owner's to weigh. A night with no run queued
  buys nothing: half of the whole nights' hours were idle.
- *Leaves unmeasured:* the wall draw; whether use rises when a run is queued for the night.

**(B) Rented cores.**

- *What `fastchess.sh` needs there:* the repository at the commit; g++ 13.3 (DEC-049), cmake, ninja, git; fastchess
  alpha 1.8.1 build daa3ea2, the same build (another build is a harness change); `books/noob_3moves.epd`, CC0 and
  gitignored, fetched by `books/fetch_book.sh` against its pinned digest; python 3 with python-chess only for
  `BARE_FEN=1`; `/proc/loadavg` for the load guard. `.ref-builds/` it fills itself.
- *What `rating.sh` needs besides:* `ordo` on PATH, `books/8moves_v3.pgn`, the seven anchors at the manifest's paths
  answering its `id name` with its md5 (`references.tsv`), and the network for the CCRL list (`tools/ccrl_rating.py`).
  The md5s do not travel: Weiss 1.1 is a `-march=native` build that reproduces on this CPU and gcc 13 only, and Stash
  v30.0's PGO build gives a new md5 each time (`adocs/data/S264_anchors.md`); a rebuild there is a new manifest row
  and a new probe of each anchor.
- *The anchors' licences, for copying them to a rented host.* **Clear:** Weiss 1.1, Stash v21.0 and v30.0 are GPL-3.0
  (the licence files in their clones; S264_anchors.md records Weiss 1.1's and Stash v30.0's). GPLv3 section 2 lets
  others "provide you with facilities for running those works", exclusively on one's behalf and under one's control,
  which a rented host is; building from the tagged source there avoids carrying binaries at all. Blunder 7.1.0 and
  8.5.5 carry the MIT permission notice in their `LICENSE` ("to use, copy, modify, merge, publish, distribute"), so a
  copy with the notice is permitted. **Not clear:** Leorik 2.1 and 2.4 are the author's release zips, with no licence
  file in either zip or its readme; the tree records no licence for those releases (one preparation document calls the
  project MIT, unchecked against them). Downloading each release on the rented host from the author's release page
  avoids redistributing it; it does not settle the licence.
- *DEC-143 on the new machine:* a fixed-rounds A/A of 1000 games before its first verdict (4 to 11 minutes at the
  sizes below), read with `adocs/data/S105_pairs.py` and `tools/forfeit_report.py`; the band is that machine's own
  from then on.
- *What changes regime.* **DEC-195:** a VM exposes no cpufreq governor; the pre-registration records "none exposed"
  and the host's clock is invisible. **DEC-048 and DEC-050:** one game per vCPU, but a vCPU is a hyperthread on
  AWS's Intel `c7i` and `m7i` and a whole core on its AMD `c7a` and `m7a` (AWS's documentation, not re-read today;
  Hetzner's page does not say); the contention differs from two games per Coffee Lake core -- variance, not bias, by
  DEC-048's argument, and the A/A measures it. **`-march=native`:** a build there targets that CPU (AVX-512 on
  Sapphire Rapids and Zen 4); both sides are built there, so a pair stays fair, and the node count must equal the
  commit's `Bench:` line. **Depth:** the listed server clocks are 3.2 to 3.7 GHz against this CPU's 3.7 base and 4.7
  turbo, so a fixed 8+0.08 there is likely a shorter effective control, and a search change's value
  depends on depth (DEC-019's lesson); a verdict there and one here are not the same measurement until one pair has
  been played on both. **The drift series and the 32+0.32 readings** compare HEAD with a fixed commit over time: a
  point taken on another machine is off the series, so they stay on the workstation, as do S267's and S152's
  gauntlets, whose regime is the CCRL list's. **DEC-363's bins:** a neighbour's load shows as a dip; a symmetric dip
  stands and an asymmetric one voids; dedicated vCPUs (AWS `c7`/`m7`, Hetzner CCX) or a dedicated server reduce it,
  shared vCPUs invite it. **Spot:** an interruption is a stop the owner did not command, so an SPRT on spot is void
  under DEC-362 as written; spot fits runs that restart cheaply -- an A/A, datagen through the top-up and merge, a
  lane from its `checkpoint.json` -- unless a decision extends DEC-362 to preemption.
- *The scaling, an estimate:* at a fixed control the games an hour follow the concurrency, not the core's speed:
  this machine plays 2110 an hour at 12 concurrent games, 176 a slot, so a host at one game per vCPU plays about
  176 x vCPU an hour, give or take 15 % (the time manager's use of the clock and the adjudication rate move with
  depth; unmeasured).
- *List prices as published, read 2026-12-01 and not re-read since.* AWS rows: instances.vantage.sh, a third-party
  listing of AWS's published prices, its default listing, region not labelled, its pages stamped updated 2026-12-01
  00:41; spot prices there are a snapshot and move by the hour. Hetzner rows: hetzner.com's own price pages for its
  cloud (CCX) and dedicated (AX) servers, euro, excluding VAT. Typed by hand from those pages the same day; this step
  could not check them again (no network at the fast check). **Every price below is a list price as of 2026-12-01 and
  is re-read from its source before any money is spent.** The games-an-hour column is this step's estimate (the
  scaling bullet above), not a measurement:

| host | vCPU | games an hour, estimated | on demand, list 2026-12-01 | per 1000 games | spot, list 2026-12-01 | per 1000 games |
|---|---|---|---|---|---|---|
| AWS `c7i.8xlarge` (Sapphire Rapids) | 32 | 5630 | $1.428/h | $0.25 | $0.743/h | $0.13 |
| AWS `m7i.8xlarge` (Sapphire Rapids) | 32 | 5630 | $1.613/h | $0.29 | $0.713/h | $0.13 |
| AWS `c7a.16xlarge` (EPYC 9R14) | 64 | 11250 | $3.284/h | $0.29 | $1.139/h | $0.10 |
| AWS `c7i.24xlarge` | 96 | 16880 | $4.284/h | $0.25 | $1.875/h | $0.11 |
| AWS `m7a.24xlarge` (EPYC 9R14) | 96 | 16880 | $5.564/h | $0.33 | $1.565/h | $0.09 |
| Hetzner CCX53, dedicated vCPU (AMD) | 32 | 5630 | EUR 0.7267/h | EUR 0.13 | -- | -- |
| Hetzner CCX63, dedicated vCPU (AMD) | 48 | 8440 | EUR 1.1626/h | EUR 0.14 | -- | -- |
| Hetzner AX102, Ryzen 9 7950X3D, 16 cores | 32 | 5630 | EUR 259/month + EUR 129 setup | EUR 0.06 at full use | -- | -- |
| Hetzner AX162, EPYC 9454P, 48 cores | 96 | 16880 | EUR 614/month + EUR 304 setup | EUR 0.05 at full use | -- | -- |

  **A slow-class verdict** (the ledger's mean, 8 h 23 m at 2011 games an hour, about 16900 games) costs $4.3 to
  $5.6 on demand in 1 to 3 hours, $1.6 to $2.2 on spot, EUR 2.2 to 2.3 on CCX; the workstation spends 8 h 23 m and
  1.1 to 1.7 kWh on it. **S126 and S127 at the middle estimate below**, about 48 h here or 100000 games at 8+0.08's
  price, would cost about $26 to $34 on demand, $9 to $13 on spot, EUR 13 to 14 on CCX. **A phase-two `{0, 2}`
  verdict** (about 262000 games: the plan's `{0, 5}` midpoint, 41861 games, times (5/2)^2, F09's arithmetic) costs
  **$66 to $86 on demand** in 15.5 to 46.5 hours, **EUR 34 to 36 on CCX**, $24 to $35 on spot (void for an SPRT under
  DEC-362 as written), or EUR 13 to 17 on a dedicated server kept at full use (AX162 and AX102: 46 and 15 such verdicts
  a month for EUR 614 and 259); the workstation spends 124 h and 17 to 26 kWh on it. On demand, spot and CCX are 261.6
  times the lowest and highest per-1000 price of their kind in the table, to four places (0.2536 to 0.3296, 0.0927 to
  0.1320, 0.1291 to 0.1377); the dedicated servers' are the month's price over 720 h at the estimated games an hour,
  setup not counted; the energy is 124 h at section (A)'s 134 to 206 W.
- *Risks:* setup, an account and billing in the owner's name; a result taken at a different effective depth read as
  if it were the workstation's; PGNs of 10 to 70 MB a verdict to carry back to the archive.
- *Leaves unmeasured:* everything about the host until its A/A, its nodes per second against the workstation's, and
  one verdict replayed on both.

**(C) The MacBook, for what it can carry.**

- *The record (DEC-111):* S024's three runs there reached no verdict: one aborted at a power transition after 2582
  games, two interrupted after 3 h 55 m and 5 h 12 m -- "this machine has twice survived four to five hours of a
  full-core match"; the POWER rule's run drained it from 78 % to 1 % and hibernated mid-match. It was never
  calibrated (DEC-143 rejected it), and DEC-266 does not cover its timing noise.
- *What it carries:* what it carries now -- documents, agent work, and src/ written in a worktree under DEC-260,
  beside a workstation match. Possibly node-limited work whose output does not depend on speed (datagen at
  `--nodes`, the tuner's fits), if `chesso bench` there equals the commit's `Bench:` line (not checked in the window),
  on mains power, at the cost of the laptop's own use and a multi-gigabyte transfer through the archive.
- *What it does not:* a match. A verdict there is a third regime, and the POWER rule and DEC-111 are its record.
- *Costs:* nothing new. *Risks:* none beyond today's. *Leaves unmeasured:* all of its matches.

**(D) As things are.**

- *Changes:* nothing. *Costs:* the calendar: 5.9 h of runs a calendar day while active, 4.05 with the dark stretch;
  the remaining order below at those rates. A run to the cap needs a DEC-362 resume at every shutdown, each a segment
  test that can void it.
- *Risks:* the dark stretches; and past the mark, phase two's narrower bounds: `{0, 2}` at the midpoint is about
  262000 games, 124 h here (F09's arithmetic), **21 to 31 calendar days a verdict** at these rates.
- *Leaves unmeasured:* nothing new; it is the record.

**Recommended: (A) now, nights with a run queued; and (B) qualified by a step before phase two, not before.** Leave
the workstation on the nights a run is queued, the coordinator launching the longest ready run before the owner's
evening ends: it keeps every regime this project's numbers sit on, costs 1.6 to 2.5 kWh a night, and the record's
whole nights already bought 5.8 hours each; it takes section (4)'s main path after S267 (S126, S152, S127, 61.8 h at
the middle) from about 10.5 to 15 calendar days (5.90 and 4.05 h a day) to about 8 at the record's use of a whole
night (8 h a day, estimated), or about 5 if queued nights reach 90 % use (13 h a day, unmeasured). Then, before the
bounds narrow, one step qualifies one dedicated rented host -- its A/A, its nodes per second against the
workstation's, one verdict replayed on both, and a decision on spot against DEC-362 -- with the drift points, the
32+0.32 readings and the gauntlets kept on the workstation; on demand that is about $4.5 to $5.9 of play (the A/A's
1000 games and a slow verdict's 16900, at the table's 0.2536 to 0.3296 per 1000), EUR 2.3 to 2.5 on CCX, before setup.
Renting through phase two is a further ruling, taken on that step's result, and its price is not small: **$66 to $86
a `{0, 2}` verdict on demand, EUR 34 to 36 on CCX**, $24 to $35 on spot only if a decision extends DEC-362 to
preemption, or EUR 259 to 614 a month for a dedicated server that plays 15 to 46 such verdicts at full use (section
(B)). **Reason:** for phase one the record's limit is hours the machine is on with a run queued (52 % of its up
hours were busy), and that is free to fix; at phase two's bounds a verdict is 124 h here, 21 to 31 calendar days at
the observed rates, which only more cores fix -- and at $66 to $86 a verdict the money is the owner's to weigh
against those weeks, which is why the recommendation spends only the qualifying step's few dollars before phase two
and leaves the renting itself to a ruling made on a measured regime. (Corrected at the fast check: this sentence
first quoted a phase-one slow verdict's $2 to $6 as the phase-two price.)

### (4) The remaining order in calendar days

Open at `81db9a3`, machine work only, at the class means `tools/ledger.py` prints (fast 1 h 39 m, slow 8 h 23 m, all
67 5 h 46 m) and the four 32+0.32 rows (S132 v2 6 h 08 m, S283 8 h 48 m, S110 6 h 44 m, S111 10 h 11 m, mean 7 h 58
m). The cost section itself is S346's. Fits and costs from this record: the eight families' screens 0 h 26 m to 6 h
53 m, mean 2 h 40 m; their six cost runs mean 1 h 52 m.

**At `81db9a3`, before S267 ran**, the main path was S267's reading (8.5 h, priced by `adocs/data/S267_reading.sh`:
gauntlet 3 h 28 m to 3 h 36 m, drift 57 m, 32+0.32 3 h 40 m to 3 h 45 m), S126 and S127: 29 / 57 / 72 h, 4.9 / 9.6 /
12.2 days at 5.90 h a day, 7.1 / 14.0 / 17.7 at 4.05, 3.6 / 7.1 / 9.0 at 8, 1.6 / 3.1 / 4.0 at 18; and a tail "only
if the reading is short", S102's screen, S266 and S133, 18.5 to 38.7 h. It is restated below as the reading fell.

**2026-12-01, S267's reading as run: 10 h 45 m of runs against the 8.5 h priced.** Each run directory's stamp to the
newest file inside it (this script's `stamp` reading; fastchess's own `Total Time` in each console agrees within a
minute): the first gauntlet `s267_gauntlet_20261201_025232`, 02:52:32 to 06:05:03, 3 h 12 m 31 s, void (DEC-370); the
drift point `s267_drift_20261201_060743`, 06:07:43 to 07:00:03, 52 m 21 s; the second gauntlet
`s267_gauntlet_20261201_070037`, 07:00:37 to 10:12:31, 3 h 11 m 55 s; the 32+0.32 run `s267_ltc_20261201_101615`,
10:16:15 to 13:44:48, 3 h 28 m 33 s; all under the main tree's `.tuning/`, read from file times and the consoles
`.tuning/s267_*.console` (first line, `Total Time`, last `Games:` line), no PGN. **10 h 45 m of runs over 10 h 52 m on
the clock; 7 h 33 m without the void gauntlet**, under the 8.5 h: every run was shorter than priced -- the gauntlet's
4676 games at 1470 an hour against S152's 1349 and S264's 1299, the drift point's 2000 at 2297 against 2110, the
32+0.32 run's 2000 at 575 against 534 to 545 -- and the overrun is the void gauntlet played again.

**The tail as it fell: outcome (a).** DEC-372 (1) moved S102's screen, S266 and S133 to the reserve, each returning
only by a decision, so they leave the order. DEC-372 (3) set the machine's order: S126, then S152's claim at both
controls, then S127 while the network is parked (behind the first shipped net once the owner opens it), earlier
whenever the machine would otherwise idle. S152 enters the path; nothing else is re-priced.

| entry | low | middle | high | priced from |
|---|---|---|---|---|
| S126 | 3.7 h | 25.4 h | 35.7 h | as at `81db9a3`: fit 2, 3.5, 7 h (this record's screens); its SPRT fast, fast, slow; S083's 20 h 17 m of guard verdicts (S289, S292, S293) in the middle and high |
| S152 | 10.1 h | 13.6 h | 31.6 h | the 10+0.2 gauntlet 3.18 h, S267's second gauntlet (fastchess's 3 h 10 m 55 s for the same 4676 games); the second control is not chosen, so S152's own estimates (its "Cost with S264's manifest", scaled from 1349 an hour, unmeasured): 20+0.4 6.9 h, 30+0.6 10.4 h (the median of the five it lists), 120+1 28.4 h |
| S127 | 16.8 h | 22.8 h | 27.6 h | as at `81db9a3`: lane 9 h (S261's 8 h 54 m); SPRT fast, all-67 mean, slow; 32+0.32 verification S132 v2's 6 h 08 m, the four rows' mean, S111's 10 h 11 m |
| **main path, S126, S152, S127** | **30.6 h** | **61.8 h** | **94.9 h** | |
| *reserve since DEC-372 (1), only if a decision returns them:* S102's screen, S266, S133 | 18.5 h | -- | 38.7 h | as at `81db9a3`: each a screen (2 h 40 m) and a cost (1 h 52 m) and one SPRT, fast to slow; an H0's bisection leg adds about 8.4 h each |

| rate | main path, low / middle / high | the reserve three, if returned |
|---|---|---|
| observed while active, 5.90 h of runs a calendar day (2026-10-08 to 11-13) | 5.2 / 10.5 / 16.1 days | 3.1 to 6.6 days |
| observed over the window with the dark stretch, 4.05 h a day | 7.6 / 15.3 / 23.4 days | 4.6 to 9.6 days |
| (A), nights on at the record's use, about 8 h a day, estimated | 3.8 / 7.7 / 11.9 days | 2.3 to 4.8 days |
| (A) with a run queued every night at 90 % use, about 13 h a day, estimated and unmeasured | 2.4 / 4.8 / 7.3 days | 1.4 to 3.0 days |
| the plan's 18 h a day | 1.7 / 3.4 / 5.3 days | 1.0 to 2.2 days |

S126's own price (its step file's section 7, under DEC-371, written after the `81db9a3` table) is 7.4 / 21 / 89 h with
the corpus kept: one `{0, 5}` SPRT and no bisection, but its high end holds the fit's worst case at the 80000-epoch cap
(31 h), S083's three guard verdicts (20.3 h) and some tooling (gates, `gate_extra`, the Debug self-play) the rates
here leave out. In S126's row it gives a main path of 34.3 / 57.4 / 148.2 h, 5.8 / 9.7 / 25.1 days at 5.90 h a day;
the middle barely moves and the high end grows by half.

Also on the machine and not priced here: S345's hour of timings; S032's and S030's timings (behaviour-neutral, DEC-266,
30 to 60 minutes each with perturbations); S129's SPRT if it is built. Gates and tooling are on neither side of these
tables: the record's runs-without-tooling rate is set against runs-without-tooling hours.

### (5) No option is taken

Nothing was bought, rented or configured; no harness, script or schedule changed. The options are the owner's.

### How each accept is met

- **(1)** `adocs/data/S347_machine_hours.txt`, by day and by class, verdicts from `git log` and the rest from the
  consoles' own stamps; what is estimated and what is lost is in the table above and the file's foot.
- **(2)** Section (2): the `Run |` line, its writers and its cost; proposed, not built.
- **(3)** Section (3): four options in DEC-265's form, each priced, the rates list prices read 2026-12-01 with their
  sources and to be re-read before any spending; a phase-two verdict priced beside a phase-one one; what a second
  machine does to DEC-195, DEC-048 and DEC-050, DEC-143, DEC-362, DEC-363 and the drift series.
- **(4)** Section (4): the order after S267 (S126, S152, S127) in calendar days at the observed rates and at 18 h a
  day, with S267's hours as run; `plan.md` is the coordinator's to restate, with the sentences below.
- **(5)** Section (5).

## 2026-12-01: the fast check, and what changed (the implementer)

Documents and the script's count only; nothing built, played or fetched. Re-checked against the script's output,
the ledger and the step's own table.

1. **Medium: the recommendation quoted a phase-one price for a phase-two verdict.** "At about $2 to $6 a verdict"
   is a slow phase-one verdict (16900 games); a `{0, 2}` verdict is about 262000. Re-derived from the table: $66 to
   $86 on demand, EUR 34 to 36 on CCX, $24 to $35 on spot (void for an SPRT under DEC-362 as written), EUR 13 to 17
   on a dedicated server at full use; 124 h and 17 to 26 kWh here. Added to (B)'s prices and stated in the
   recommendation with the qualifying step's own price ($4.5 to $5.9 on demand). **The recommended action stands; its
   reason changed:** "the money is small" did not hold at the right figure, so the recommendation now says the
   qualifying step is the only spend before phase two and renting through it is a further ruling at its real price.
   No other per-verdict price had the mix-up: (B)'s slow verdict and S126 and S127's middle are labelled as what they
   are.
2. **Low: "13 verdicts ended by day" counted two shutdown stops.** `adocs/data/S347_machine_hours.py` now marks a
   resumed run's earlier segments as stops (DEC-362) and counts only the last segment as a verdict's end, printing
   the stops apart. Re-run: against the run of the unchanged script the same afternoon, the output differs in the two
   S124 segment labels and the two halves lines (by day 11 verdicts and 2 stops; at night 12 and 0) and nowhere else;
   against the morning's recorded file also in the header's worktree list (`chesso-s267r` and `chesso-s352` are new).
   No figure moved for another reason. Section (1)'s sentence says 11 by day and names the two stops.
3. **Low: "to about 4 to 7" days.** The 4 rested on 13 h a day, which the table did not carry. The recommendation
   now gives the main path after S267 at about 8 days at the record's use of a whole night and about 5 at 90 % use,
   unmeasured, and the table carries a 13 h row so both figures are on it.
4. **Low: section (4) was stale since S267 ran.** S267's hours as run are added beside the 8.5 h priced (10 h 45 m
   of runs, 7 h 33 m without the void gauntlet, from the run directories' stamps and file times and the consoles'
   `Total Time`); the tail is settled as outcome (a) fell (DEC-372 (1), reserve) and the order is DEC-372 (3)'s,
   with S152 priced into it from S267's measured gauntlet and S152's own estimate of the second control. S126's own
   price under DEC-371 is set beside this step's.
5. **The rented prices** carry their source and the date read, and the step says they are list prices as of
   2026-12-01, to be re-read before any money is spent.

**For `plan.md`, at landing (the coordinator's; this step does not write it).** Its one calendar schedule and the two
cost-table cells that S267's record now prices, as sentences to set in:

- "What this costs", the sentence ending "14 to 18 days at 18 hours a day.": strike "14 to 18 days at 18 hours a
  day" with the date and add: "42 to 54 calendar days at the 5.90 hours of runs a day the workstation gave from
  2026-10-08 to 11-13, and 62 to 79 at the 4.05 it gave from 2026-10-08 to 11-30 with the dark stretch
  (`adocs/data/S347_machine_hours.txt`, its windows section; S347, 2026-12-01)."
- After it: "**The machine order after S267 (DEC-372 (3)) -- S126, S152, S127 -- is 30.6 / 61.8 / 94.9
  machine-hours (low, middle, high; S347's section (4)): 5.2 / 10.5 / 16.1 calendar days at the record's 5.90 hours
  a day, 7.6 / 15.3 / 23.4 at 4.05, and 1.7 / 3.4 / 5.3 at 18.** S126's own price, 7.4 / 21 / 89 h (DEC-371), puts
  the high end at 148 h, 25 days at 5.90. The rate is the owner's to change (S347's section (3)); until it changes,
  these are the days."
- The cost table's gate row, after "a 32+0.32 reading, about 3 h 40 m": "; S267 ran them in 52 m and 3 h 29 m with
  two 10+0.2 gauntlets of 3 h 12 m, one void: 10 h 45 m of runs, 2026-12-01 02:52 to 13:44 (S347's section (4))".
- The cost table's close row, for "S152's two gauntlets with the larger manifest": "S152's two gauntlets with the
  larger manifest, 3.2 h at 10+0.2 as S267 measured it and 6.9 to 28.4 h at the second control (S152's estimate)".

The part B row's "two to three nights" is history and stays. The other time figures in `plan.md` are hours, not
calendar days.
