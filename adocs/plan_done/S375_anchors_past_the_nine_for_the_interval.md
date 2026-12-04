id:         S375
goal:       the anchor set grows past S152's nine by a rule written first, and one reading on S152's engine says whether the 95 % interval of the anchor mean lies above 3000 at 10+0.2 and at 30+0.6
accepts:    (1) twelve candidates chosen by the selection rule below, written before the window was ranked,
            and fetched, each with its URL, bytes, sha256 and licence as its own files state it (done
            2026-12-02, below); (2) each installed by S152's Install loop and admitted or rejected by S152's
            A0 to A5 unchanged, after S370 and S371 have landed; (3) the pre-registration below ruled by the
            coordinator before the first game of a new pairing; (4) the reading of the owner's bar, **"Interval
            above 3000 at both time controls"** (the owner, 2026-12-02): R the plain mean of the per-anchor
            solves over the nine and the admitted new anchors, h = t(0.975, n-1) s / sqrt(n) (DEC-369 (1)),
            **certain if and only if R - h >= 3000 at 10+0.2 and at 30+0.6**, read once and recorded either way,
            "not certain on this engine" a valid outcome; (5) every run detached with a terminal marker, a
            self-terminating watcher and S152's census; the record and the archive as S152's
touches:    .tuning/coord/S375/ (the downloads, the preserved binary, the pins), adocs/data/ (S375_select.py, S375_reading.sh, S375_pooled.py, the window and the records), references.tsv and /home/max/ws/engines/ (the coordinator's installs and manifest commit), tests/CMakeLists.txt, DEV_MANUAL.md, adocs/data/README.md (through `.tuning/coord/S375/tracked_edits.diff`)
excludes:   DEC-258 (1)'s claim, which S152 read and which this step does not re-read or move; S152's own record and
            its stopping rule; anything of a network for this engine (DEC-378); the release's own gauntlet, which is
            a later step; changing how a candidate is asked or admitted after its install or probe is seen
            (DEC-382 (7)); chess judgement of any kind
decisions:  DEC-016, DEC-143, DEC-155, DEC-235, DEC-258, DEC-265, DEC-369, DEC-370, DEC-382, DEC-383, DEC-384, DEC-385
closes:     <!-- none: the owner's rulings of 2026-12-02 on S152's reading -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185); the coordinator holds the runs
done:       2026-12-04 08:19 -- certain by DEC-385 (DEC-389): R - h 3023.17 at 10+0.2 and 3029.91 at 30+0.6 over sixteen anchors, the claim's nine and the seven admitted (`adocs/data/S375_ext_10_reading.txt`, `adocs/data/S375_ext_30_reading.txt`); accepts (1), (3) and (4) hold, (2) as amended by DEC-385 (6), (5) with the archive `chesso_S375_extension_2026-12-04.tar.xz` (66884100 bytes, sha256 `778c2a52992d0a754853c34c2b71a77d098df4df574e8e3d7e4abde265ea4f05`) in the owner's archive folder; the suite in both builds green at the closing commit (`tools/gate.sh`, the coordinator's)

## Why

S152's claim was read on 2026-12-02: R 3034.87 over nine anchors at 10+0.2, h 37.32, so the 95 % interval of the
anchor mean is 2997.6 to 3072.2. The sd of the nine solves is 48.55, where S152's pre-registration assumed about 28
(S267's six). The mark is met as DEC-258 (1) defines it, the point estimate; the interval's lower end is 2.4 under
3000. The owner then ruled, on 2026-12-02, verbatim:

- "we need to donwload new engines in order to evaluate better the elo."
- "We will start with the network once the elo is certain", and, asked what certain means: **"Interval above 3000 at
  both time controls"** -- 10+0.2 and 30+0.6.
- Phase one (no network) is closed in a reasonable manner and the engine versioned; the release gets its own rating
  later.

The anchors' disagreement is what sets h: each solve's game noise is 11 to 30, root mean square near 17 (the nine
ordo95 over 1.96), while the nine solves spread with sd 48.55. More games against the same nine do not shrink that;
more anchors do, as t(0.975, n-1) / sqrt(n). This step extends the set and reads, on S152's engine, whether R - h >=
3000 at both controls over the nine and the new anchors.

## The selection rule (written 2026-12-02 at about 21:10 CET, before the window was ranked)

Written into this file in one write before `S375_select.py` was run on the page and before any release page of
this step was read. What was known when it was written: S152's whole record, including
`adocs/data/S152_candidates.tsv`, which names the engines S152 checked in 2850 to 3150 and why each passed or was
passed over; so the rule is fixed before the ranking, not in ignorance of the list. The coordinator's rulings of
2026-12-02 for this step fix the window, the order, the count and the exclusions; the rest is S152's rule as
written.

**Source.** The CCRL Blitz list computed 2026-11-28, the page S152's claim saved,
`.tuning/s152_gauntlet_20261202_133616/ccrl_list.html` (2456305 bytes, sha256 `3f10ed0a...7efacbba2`; S152's
selection read S267's copy of the same list, sha256 `1711717d...`, whose rows are the same: only the CDN tokens
differ, S152's install record). Read offline by `adocs/data/S375_select.py`, which parses each row with
`S152_select.py`'s own `entries()`, so R1 and R2 are applied to the same cells S152's were. Nothing fetched.

**R1, the entry**, as S152's: a 1CPU entry (no `<n>CPU` suffix), its name ending ` 64-bit`, and its name with
` 64-bit` stripped unique on the list.

**R2, a firm rating**, as S152's: the list's interval at +/-20 or tighter, both sides.

**The window and the order** (the coordinator's ruling; it replaces S152's slots and R3): list rating **2850 to 3150**
inclusive, one window; ranked by the distance of the list rating from 3000, nearer first; ties by the firmer
interval (the larger of + and -, smaller first), then by the list name in byte order.

**Out before R4 and R5** (the coordinator's ruling):

- *By family*: every family already in the set -- Blunder, Leorik, Stash, Weiss, Nawito, Puffin, FabChess.
- *By S152's own rejections, which stand and are not replayed*: Amoeba 3.4 and Supernova 2.4 (each voided its own
  probe), Protector 1.9.0 and Invictus r382 (neither builds here), MinkoChess 1.3 (twelve search threads by default).
  Supernova 2.4 lies outside the window; it is named for completeness.
- *Back in*: **Asymptote 0.8 and Daydreamer 2.0.0-pre2 re-enter as candidates.** Each failed S152's install only
  because the tool sends `quit` together with `uci`, which S370 fixes and which lands before any install of this
  step. Daydreamer's one disconnect in 8 smoke games (S152's install record) is a fact its probe tests under A1; it
  is not a rule of this selection.

**R4, one entry per family**, as S152's: a family is an engine's name without its version; engines one author
publishes under two names are one family where the release pages say so. Among the twelve, the first in the order
takes its family.

**R5, the practical conditions**, S152's 1 to 7 as written (licence published and permitting use; runs here --
the author's Linux x86-64 binary at a level this CPU executes, AVX2 and BMI2 without AVX-512, against at most this
machine's glibc 2.39, or a source release that builds with what is installed and fetches nothing while it builds;
UCI; one search thread by default; `Hash` 128 accepted; no known habit that voids a run; fetchable without naming
the project), checked in that order from the author's release page or repository, the licence from the release's
own files. Two clarifications, neither a change: R5.2's "what is already installed" is read on this machine tonight
by `command -v` (gcc 13.3, make, cmake, go, cargo and rustc are present), so a Rust source with no external crate
builds offline and passes, and one with any crate does not; R5.4 is read on every option that sets search threads,
whatever its name (`Threads`, `SMP`, `Cores`), S152's finding on MinkoChess. R5.4 and R5.5 are read from the
documentation now and confirmed from the engine's own `uci` answer at the probe.

**Carried, not re-fetched.** A row S152 checked on 2026-12-01 against R5 (`S152_candidates.tsv`) carries S152's
finding, with its evidence, unless a ruling above says otherwise: the releases are the same, and two days do not
change whether a 2016 binary exists. A row S152 passed as a candidate and the coordinator has not excluded (Sentinel
2.0, the only one) is checked again here.

**The count** (the coordinator's ruling): **twelve candidates are fetched**, in this order. A candidate that fails R4
or R5 before its download is passed over for the next, the reason recorded. An archive fetched only to read its
licence or its contents and found to fail R5 is recorded and is not one of the twelve. Stop at twelve or when the
window is exhausted. The number is fixed now, before any probe; about half are expected to fail the install or the
probe, and admission is S152's A0 to A5 unchanged.

## The rule applied (2026-12-02, 21:10 to 21:25 CET; nothing compiled, no engine started)

Written by the implementing agent (Opus 5.5, briefed by the coordinator) while S152's second control held every core.
`adocs/data/S375_select.py` ran on the page at 21:10:08 (0.17 s of CPU) and wrote
`adocs/data/S375_ccrl_window_2026-11-28.tsv`: 447 rows of the page inside 2850 to 3150, of which 65 fail R1 (57
multi-CPU entries, 7 not 64-bit, Zahak 7.1 on two rows) and 48 fail R2; 334 are ranked, the same 334 S152's three
upper slots held (102 + 126 + 106); 19 of them are out by the rulings, 315 candidates. R4 and R5 were then checked in
that order from 21:11, from each engine's repository by `api.github.com` and `raw.githubusercontent.com` (release
lists, licence files, build files, README option lists; no engine source read for how it plays), and from the
authors' pages where there is no repository. Rank 24 filled the twelfth place.

| rank | entry | list | +/- | games | verdict | rule and evidence |
|---|---|---|---|---|---|---|
| 1 | Gogobello 2.2 | 2999 | 8 | 4814 | passed | R5.2, carried: no Linux release, closed-source freeware (`S152_candidates.tsv`) |
| 2 | Altair 3.0.0 | 2999 | 15 | 1147 | **1st** | github.com/Alex2262/AltairChessEngine, tag `v3.0.0`: release binaries for Windows and macOS only; built here from the tag (`makefile`, g++, fetches nothing); MIT, the repository's `LICENSE` on `master` -- **the tag itself holds no licence file** (below) |
| 3 | Dirty Urusel | 2999 | 18 | 897 | passed | R5.2: the authors' page (sites.google.com/view/dirtychess) calls Dirty a Windows engine; its Google Drive zip, fetched to read (21:15), holds `Dirty.exe`, a book, a readme and a picture |
| 4 | Bagatur 3.7d | 2999 | 19 | 696 | passed | R5.2: Java (github.com/bagaturchess/Bagatur, the release an 18.7 MB zip); no JVM here |
| 5 | Nalwald 16 | 2998 | 14 | 1513 | passed | R5.1: no licence -- the tag `16` has no licence file and its README's "License" section reads "Copyright © Jost Triller" and nothing else (Linux binaries exist) |
| 6 | Counter 3.7 | 3003 | 16 | 991 | **2nd** | github.com/ChizhovVadim/CounterGo, release "Counter 3.7", tag `v1.37.0`: the author's `counter-3.7-linux-amd64`; GPL-3.0 |
| 7 | Godel 7.0 | 2996 | 8 | 5221 | passed | R5.7, carried: the author's page answers a Google sign-in |
| 8 | Rengar 2.1.1 | 2996 | 12 | 2082 | passed | R5.1: github.com/teswayze/rengar has no licence file and its README states none (release `v2.1.1` is one Windows exe) |
| 9 | Marvin 3.5.0 | 2996 | 16 | 1086 | **3rd** | github.com/bmdanielsson/marvin-chess, `v3.5.0`: the release zip's `linux/marvin_64bit_popcnt`; GPL-3.0 |
| 10 | Topple 0.7.5 | 3004 | 16 | 1098 | **4th** | github.com/konsolas/ToppleChess, `v0.7.5`: release binaries Windows only; built here (CMake; Catch2 and the Syzygy code are in the tree, nothing fetched -- unlike 0.8.1, which S152 passed over for its FetchContent); MIT |
| 11 | FabChess 1.15 | 2995 | 15 | 1288 | out | family in the set |
| 12 | Drofa 3.1.0 | 2995 | 19 | 755 | **5th** | github.com/justNo4b/Drofa, `3.1.0`: the author's `Drofa_3.1.0_linux`; MIT (the tag's `LICENSE`; the README says the same; the repository reads GPL-3.0 today) |
| 13 | Pingu 4.0.0 | 2994 | 13 | 1823 | **6th** | github.com/WillChing01/Pingu, `v4.0.0`: release is one Windows exe; built here (`Makefile`, g++ `-std=gnu++20 -mavx2 -static`, the network in `include/weights.h`); MIT |
| 14 | Inanis 1.5.0 | 2994 | 17 | 998 | **7th** | github.com/Tearth/Inanis, `v1.5.0`: the author's `linux_64bit_x86-64_popcnt_bmi2` build; GPL-3.0 (`LICENSE.md` in the zip) |
| 15 | Rodent IV 022 | 2992 | 13 | 1695 | passed | R5.2: no release of 0.22 -- github.com/nescitus/rodent-iv has no tag or release, and the author's download page (pkoziol.cal24.pl/rodent/download.htm) offers Rodent III and older only |
| 16 | Amoeba 3.1 | 2992 | 14 | 1395 | **8th** | github.com/abulmo/amoeba, `v3.1`: the author's `amoeba-3.1-linux.tar.xz`; GPL-3.0. **The family of Amoeba 3.4**, whose probe S152 rejected on uppercase promotions (below) |
| 17 | Calvin 4.0.2 | 3008 | 16 | 1111 | passed | R5.2: Java (github.com/kelseyde/calvin-chess-engine: a jar, a Windows exe and a 125 MB zip) |
| 18 | Bread 1.6.0 | 3008 | 17 | 927 | **9th** | github.com/Nonlinear2/Bread-Engine, `v1.6.0`: release is one Windows exe; built here (CMake 3.20 or later, 3.28.3 installed; the network under `neural_networks/` embedded at build time; Fathom in the tree; nothing fetched); GPL-3.0 |
| 19 | Halogen 8.1 | 3008 | 18 | 830 | **10th** | github.com/KierenP/Halogen, `v8.1`: release binaries Windows only; built here (`Halogen/src/Makefile`, g++ `-O3 -flto -march=native`; the network file is `#include`d); GPL-3.0 |
| 20 | Lc0 0.24.0 w591226 | 3008 | 18 | 864 | passed | R5.2: `v0.24.0`'s release assets are Windows and Android builds only |
| 21 | Mr Bob 1.0.0 | 2990 | 15 | 1184 | **11th** | github.com/bobsquared/Mr_Bob_Chess, `v1.0.0`: its binaries zip, fetched, holds two Windows exes; built here (`src/Makefile`, `make engine`, g++ static with popcnt); GPL-3.0 |
| 22 | Francesca 0.34a | 2989 | 15 | 1290 | passed | R5.2, carried from S152's check of the same author's page for 0.32: Windows WinBoard builds only |
| 23 | Vengeance 3.0.0 | 2988 | 10 | 3182 | passed | R5.2, carried: no release or tag |
| 24 | Monolith 2 | 3012 | 14 | 1291 | **12th** | github.com/cimarronOST/Monolith, release "Monolith 2", tag `v2.01`: the author's `Monolith-x64-pext`; GPL-3.0 |

**Not reached**: rank 25 on. By what was read while checking the ones above, the next would be Coco 1.5.1 (25, Linux
binaries, GPL-3.0), Elixir 2.0 (27, a Linux binary, GPL-3.0) and Sentinel 2.0 (29); PeSTO 2.210 (26) is passed on
R5.1, carried. None of them was fetched or checked in full.

**Asymptote 0.8 and Daydreamer 2.0.0-pre2 are in the window and not reached**: ranks 123 (2941, 59 from 3000) and
214 (2899, 101 from 3000). The ruling puts them back in the order and the order does not reach them; no reason
against them was seen. Other versions of the twelve families later in the order (Marvin 3.6.0 at 70, Topple 0.8.1
at 71, Amoeba 3.2 and 3.3 at 50 and 56, Counter 3.5 at 107) are R4's.

**R4 among the twelve**: twelve families, none in the set, none sharing an author on the pages read.

**R5.4 and R5.5 as read now**, to be confirmed from each engine's own `uci` answer at the install:

- Stated: Inanis 1.5.0, `Threads` default 1 and `Hash` default 2 MB (README); Monolith 2, `Threads` default 1,
  `Hash` default 128, and an `SMP` combo that picks the parallel algorithm, not a thread count (README); Drofa 3.1.0,
  `Threads` 1 to 172 and `Hash` 16 to 65536, defaults not stated (README); Topple 0.7.5, `Hash`, `Threads`,
  `SyzygyPath`, `SyzygyResolve`, `Ponder`, defaults not stated (README).
- From option strings in the binaries (read with `strings`, nothing run): Marvin 3.5.0 prints its `Hash` and `Threads`
  defaults at run time (the zip's `marvin.ini` sets `NUM_THREADS=1`, `HASH_SIZE=32`) and has **`OwnBook` default
  true**; Amoeba 3.1 prints `Hash` and `Threads` at run time, as S152 found for 3.4.
- Not documented: Altair 3.0.0 (its release notes add multi-threading), Counter 3.7 (Lazy SMP), Pingu 4.0.0, Bread
  1.6.0, Halogen 8.1 (multi-threaded), Mr Bob 1.0.0.

**R5.6, read now**: the twelve release notes state no crash, hang or time-loss defect for their own versions (Bread
1.6.0's says it "should no longer crash during engames", a fix in that version). Marvin's `OwnBook` default true is
not a need for a book; it is installed without its zip's `book.bin` and `marvin.ini`, as Nawito was without its
`Nawito.ini`, and the install confirms no `book.bin` beside the binary or in the run's directory.

**R5.2 for the six author binaries, read without running them**: Drofa and Marvin need glibc 2.14 at most, Amoeba
2.17 (this machine has 2.39); Counter (Go), Inanis (static-pie) and Monolith (static) need none. `objdump -d`
finds no AVX-512 register in Drofa, Marvin, Amoeba, Inanis or Counter; Monolith's 339 `zmm` instructions all lie in
0x551c8b to 0x5b94d1, the top of its 0x400630 to 0x5c62db text, and are plain moves and broadcasts (`vmovups`,
`vmovdqu64`, `vmovdqa64`, `vmovntdq`): the statically linked C library's string routines, which that library selects
at run time only on a CPU that has AVX-512. The probe runs it all the same. The six builds use `-march=native` or a
level below it (Pingu's `-mavx2`, Mr Bob's popcnt, Altair none).

**Altair 3.0.0's licence.** R5.1 asks for a licence "published with the release". The tag `v3.0.0` holds none; the
repository's `LICENSE` (MIT, "Copyright (c) 2023 Alex2262", the release's own year and author) was added after it
and is fetched beside the source. Read here as the author's licence for the repository's releases, which is how S152
read Amoeba's and Asymptote's ("the repository's `LICENSE`"); the coordinator may rule it out, and then the
thirteenth in the order, Coco 1.5.1, takes the place.

**Amoeba 3.1.** The ruling excludes Amoeba 3.4 by version, and the rule keeps 3.1: R4 is one entry per family among
the twelve, and R5.6 asks for a defect "stated for that version in its own release notes or the list's notes",
which 3.1's notes do not state. What is known beside the rule: 3.4, the same author's engine two years later, voided
its probe with 13 promotions sent as `f2e1Q`, an uppercase piece letter (S152, ruling 7). If 3.1 writes promotions
the same way, its probe voids under A1 in at most 21 minutes and nothing else is lost. It is kept as the rule reads;
the coordinator may exclude it before the install, and then Coco 1.5.1 is the twelfth.

## What was fetched (2026-12-02 21:15:13 to 21:17:53 CET, `curl -sS -L --fail -A 'Mozilla/5.0'`, nothing run)

Under `/home/max/ws/chesso/.tuning/coord/S375/anchors/<name>/download/`, execute bits removed; every command, exit,
size and sha256 in `.tuning/coord/S375/fetch_log.txt`. 21 files, 23742344 bytes: the twelve candidates' 20 files,
22338283 bytes, and Dirty Urusel's zip, fetched to read. For each author binary the tagged source is fetched beside
it for its licence file, as S152 did. `unpacked/` holds what was unpacked to be read (Inanis's and Marvin's zips,
Amoeba's tar). Free space on `/home/max/ws`: 8.0 GB before, 7.9 GB after.

| # | candidate | file | bytes | sha256 | licence, as its own files state it | kind |
|---|---|---|---|---|---|---|
| 1 | Altair 3.0.0 | `altair-v3.0.0-source.tar.gz` (github.com/Alex2262/AltairChessEngine/archive/refs/tags/v3.0.0.tar.gz) | 102615 | `0761d75b...6ffa3c` | none in the tag; `LICENSE-master` (raw `master/LICENSE`, 1065 bytes, `e7cae4cc...54b4c1`): MIT | build: `make` in the tree, binary `Altair` |
| 2 | Counter 3.7 | `counter-3.7-linux-amd64` (releases/download/v1.37.0/) | 2615077 | `4e09e5c4...243327` | GPL-3.0, `LICENSE` in the tag | binary, Go, static; md5 `964704c074e52bcb51298dcfee564dfc` |
| | | `counter-v1.37.0-source.tar.gz` | 54240 | `4819c6ba...86fb55c` | the same | source of the binary |
| 3 | Marvin 3.5.0 | `marvin_3.5.0_binaries.zip` (releases/download/v3.5.0/) | 1670880 | `b2841f4f...a66210` | GPL-3.0, `LICENSE` in the tag (Fathom's MIT under `import/fathom/`) | binary `linux/marvin_64bit_popcnt`, md5 `ccca3bd706588954dd0484e3ee46b42b` |
| | | `marvin-v3.5.0-source.tar.gz` | 1074343 | `094a57a1...cb79f0b` | the same | source |
| 4 | Topple 0.7.5 | `topple-v0.7.5-source.tar.gz` | 158856 | `45b518f8...12b9c67` | MIT, `LICENSE` | build: CMake, target `Topple_0.7.5_skylake` |
| 5 | Drofa 3.1.0 | `Drofa_3.1.0_linux` (releases/download/3.1.0/) | 174712 | `db4abc37...225441` | MIT, `LICENSE` in the tag | binary, md5 `dbf7a9b07d20ad6698f81178d7ad971e` |
| | | `drofa-3.1.0-source.tar.gz` | 211360 | `5d4be1ee...6022f4c4` | the same | source |
| 6 | Pingu 4.0.0 | `pingu-v4.0.0-source.tar.gz` | 695977 | `a53e4b74...26d371` | MIT, `LICENSE` | build: `make`, binary `Pingu` |
| 7 | Inanis 1.5.0 | `inanis_1.5.0_linux_64bit_x86-64_popcnt_bmi2.zip` | 398333 | `80511f10...7660e545` | GPL-3.0, `LICENSE.md` in the zip | binary `inanis`, md5 `6c09f3a6907e0b8993d8ef03d932c5b6` |
| | | `inanis-v1.5.0-source.tar.gz` | 219030 | `da23f8f3...c8c1da` | the same | source |
| 8 | Amoeba 3.1 | `amoeba-3.1-linux.tar.xz` | 891740 | `0bbd3075...49b2d7` | GPL-3.0, `LICENSE` in the tag | binary `amoeba-3.1/amoeba`, md5 `94d633c84911a609587dcad8694ac786` |
| | | `amoeba-v3.1-source.tar.gz` | 74827 | `57d9d40e...f309f9` | the same | source |
| 9 | Bread 1.6.0 | `bread-v1.6.0-source.tar.gz` | 9738759 | `33e07b2f...270d70` | GPL-3.0, `LICENSE` (Fathom's under `src/extern/Fathom/`) | build: CMake, target `bread_engine`, binary `bread_engine_1.6.0` |
| 10 | Halogen 8.1 | `halogen-v8.1-source.tar.gz` | 281764 | `ac9b8257...4cd3fa` | GPL-3.0, `LICENSE` | build: `make` in `Halogen/src`, binary `Halogen` |
| 11 | Mr Bob 1.0.0 | `Mr_Bob_1.0.0_binaries.zip` | 1352249 | `5bd29385...210addd2` | -- (Windows exes only) | read, not installed |
| | | `mrbob-v1.0.0-source.tar.gz` | 123831 | `d8299ca0...4c71a2` | GPL-3.0, `LICENSE` | build: `make engine` in `src`, binary `bob` |
| 12 | Monolith 2 | `Monolith-x64-pext` (releases/download/v2.01/) | 2395336 | `cb70939f...c81f4575` | GPL-3.0, `LICENSE` in the tag | binary, static; md5 `192e0049d7a83a9a0e9d3fdf8c36cb61` |
| | | `monolith-v2.01-source.tar.gz` | 103289 | `594cfeb5...d88ae8` | the same | source |
| -- | Dirty Urusel, fetched to read | `Dirty_Urusel.zip` (drive.usercontent.google.com, id `1OEuRSRl...`) | 1404061 | `bf6cbd98...97cb7d5` | "Freeware" on the page | Windows only: passed on R5.2 |

Toolchains the builds need, read without compiling (`command -v`, `dpkg-query -W`): gcc and g++ 13.3.0, make, cmake
3.28.3, libc6-dev 2.39 and libstdc++-13-dev (for the static links of Pingu and Mr Bob). No submodule in any tag, no
fetch in any build file read. Nothing to install.

**Beside the downloads, kept for the pre-registration**: `.tuning/coord/S375/engine/chesso-0178dd8-native`, a `cp -p`
of `build/src/chesso` at 21:20, sha256 `e2841017...9af4ca`, S152's `cand_sha256` pin byte for byte. The claim's own
snapshot was removed by `rating.sh`'s exit trap, and the first rebuild after any commit overwrites `build/src/chesso`
with another stamp; this copy is what "the same engine" is compared against below.

## Ruled by the coordinator, 2026-12-02, on the draft's choices

The draft's pre-registration (handed back at about 21:28) put six choices; the coordinator ruled them the same
evening, before any install, probe or game:

1. **Amoeba 3.1 stays**: the rule as written keeps it, and the cost of being wrong is one probe.
2. **Altair 3.0.0 is accepted** on the repository's MIT licence by the same author.
3. **Option 1**: rebuild at the HEAD of the day, a new `adocs/data/S375_reading.sh` in S152's form, "the same
   engine" proven by the four gates, failing closed; the candidate renamed in the new PGN only after the gates
   pass; one ordo sweep over the combined PGN on the claim's 2026-11-28 page. **S152's own recorded solves for
   the nine are printed beside the combined sweep's, with each difference; they qualify the reading and decide
   nothing.** Keeping the preserved binary under `.tuning/coord/S375/engine/` was right.
4. **Fewer than three admitted**: no run, recorded as "not certain on this engine".
5. **A void second control of S152** is ruled when it happens.
6. **S370 and S371 land before the installs**; no A/A if each one's fastchess command-line diff is clean.
7. **The stopping rule** is a decision, DEC-385, the owner's ruling quoted, recorded before the first new game.
   The draft's words stand: taken once, never extended, never the better of two. It says plainly that the
   extension was decided after the interval was seen to miss 3000 by 2.4, and that the bar it is read against is
   stricter than the one the claim passed.
8. **The far anchors stay in**: the bar is read over the nine and every admitted new anchor, as the owner was
   asked. The mean over the anchors within 200 of the mark is printed beside and decides nothing.

## Pre-registration, ruled by the coordinator 2026-12-02 (nothing played)

Replaces the draft of the same evening; where it differs from the draft it says so. `adocs/data/S375_reading.sh`
and `adocs/data/S375_pooled.py` carry it (next section).

**(a) The reading.** At each control, R is the plain mean of the per-anchor solves over S152's nine and every
admitted new anchor, n of them; h = t(0.975, n-1) s / sqrt(n) over the n solves (DEC-369 (1)). **Certain at a
control if and only if R - h >= 3000**; **certain, the owner's bar, if and only if it is so at 10+0.2 and at
30+0.6.** The reader's last line at each control is `S375-CERTAIN-AT <tc>: yes|no  R <R> - h <h> = <R - h>
against 3000, n <n>`, and the verdict line is `S375-VERDICT: certain` or `S375-VERDICT: not certain on this
engine`. Printed beside and deciding nothing: the per-anchor line, the spread, the sd, the fitted line's value at
3000, the mean over the anchors within 200 of the mark (ruling 8), the random-effects interval, and S152's
recorded solve beside each of its anchors' pooled solve with the difference (ruling 3). **Resolution, stated
before it is read**: at the nine's sd of 48.55, h is 34.7 at n = 10, 30.9 at 12, 26.9 at 15, 24.1 at 18 and 22.1 at
21; at S267's sd of 28, 20.0, 17.8, 15.5, 13.9 and 12.8. The new anchors sit within 150 of 3000, and the nine's
near-mark mean was 3051.24 against R 3034.87: a set weighted toward the mark can move R if the solves depend on
the anchor's list rating (S152's fitted slope 0.0756). Reported, not corrected.

**(b) The order, in the script, not in the operator.** (1) `S375_reading.sh ext 10+0.2`; (2) its `read`, the pooled
reading at 10+0.2; (3) only if that reading ended `S375-CERTAIN-AT 10+0.2: yes`, `S375_reading.sh ext 30+0.6
<the 10+0.2 extension OUT> <S152's second-control OUT>`, which refuses otherwise before anything else
(`S375_pooled.py ready30`: `S375_VALID.txt`, a standing census, a 10+0.2 report and the pass line); (4) its
`read`. A 10+0.2 no writes `S375-VERDICT: not certain on this engine (10+0.2 no; 30+0.6 not played)` at once;
the reading is then taken again on the release by its own gauntlet. A yes and then a no is "not certain on this
engine" too. 30+0.6 pools with S152's second control as S152's own `read second` left it (its rated directory or
its void-anchor solve's); a void second control is ruled when it happens (ruling 5).

**(c) Pooling: the same engine, the same harness, the same list.** *The same engine*, the four gates of the draft,
now in the stage and written to `<OUT>/S375_gates.txt`, all required, each refusing the launch: (1) `git diff
--quiet 0178dd8 HEAD -- src cmake CMakeLists.txt` and nothing untracked there; (2) `build/CMakeCache.txt` holds
`CMAKE_BUILD_TYPE` Release, `CHESSO_PGO` off, `CHESSO_TUNE` OFF, `CHESSO_ARCH` native, `/usr/bin/c++`, which
resolves to g++ 13.3.0-6ubuntu2~24.04.1, the binary is newer than every source and answers `id name Chesso
<HEAD> native`; (3) bench 4586026; (4) `S375_pooled.py gates` against `.tuning/coord/S375/engine/chesso-0178dd8-native`
(sha256 checked, `e2841017...`): the same length, and every differing byte inside an occurrence of `0178dd8`
(where the new binary must hold the new sha) or inside the NT_GNU_BUILD_ID descriptor read from the ELF section
headers. The file's last line `S375-GATES-OK chesso-<sha> <sha256>` is the only licence the read accepts for the
rename, and only for that candidate and the run's pinned binary. *The same harness*: the stage refuses a
`rating.sh` whose fastchess call's argument lines, or whose `book=`, `tc=`, `hash_mb=`, `adjudication=` or ordo
sweep line, differ in text from `0178dd8`'s, and pins the kernel, fastchess `daa3ea2`, twelve cores and the book's
sha256 as S152 did. *The same list*: every anchor on the claim's own page (computed 2026-11-28, sha256
`3f10ed0a...`), copied into the run's OUT before `rating.sh` starts, so neither `rating.sh` nor the sweep fetches.
**Changed from the draft**: the day's list is not fetched and not read beside; the claim's page is the only list.
*Independence*: as the draft -- `-W` and `-D` fit the white advantage and the draw rate over every game of the
PGN, so a solve depends on the other pairings through those two numbers. **The draft's separate measurement is
replaced**: S152's recorded solves were fitted over the claim's 6012 games alone, so their difference from the
pooled sweep's (ruling 3's line) is exactly how far the added pairings move them through `-W` and `-D`.

**(d) How it is played and read (ruling 3).** `rating.sh` is not changed. The stage writes the claim's manifest
(`git show 0178dd8:references.tsv`, nine rows) and the extension's (the rows HEAD's `references.tsv` adds; each of
the nine must still be there unchanged; three or more, ruling 4) into the OUT, asks each new anchor its name with
`quit` only after a pause, copies the claim's page in, and runs `MANIFEST=<OUT>/manifest_ext.tsv TC=<tc>
rating.sh` on `build/src/chesso`. `read` takes the census first (`S152_load_census.py`), then the marker
(`RATING-RUN-DONE rated OK`, or `INVALID` with one or two extension anchors over the forfeit rate and nothing else,
which are dropped), then `S375_pooled.py combine` (refusing, before any ordo, a census that does not stand on
either side, a pairing of either run that does not hold 2 x rounds games, a PGN name that is neither that run's
candidate nor a row of its manifest, a run whose opponents line is not its manifest, two manifests sharing a row,
two runs at another control, rounds, Hash, concurrency or book, and the rename without the gates) and
`S375_pooled.py read`, whose output is `<OUT>/S375_POOLED.txt`.

**(e) The price**, from the claim's measured 1393.7 games an hour at 10+0.2 and, at 30+0.6, that rate over k = 3
(S152's range 1470 to 1299 games an hour in brackets); the second control's own rate replaces the 30+0.6 figures
once it is read:

| admitted m | games | 10+0.2 | 30+0.6 |
|---|---|---|---|
| 3 | 2004 | 1.44 h | 4.31 h (4.09 to 4.63) |
| 6 | 4008 | 2.88 h | 8.63 h (8.18 to 9.26) |
| 9 | 6012 | 4.31 h | 12.94 h (12.27 to 13.88) |
| 12 | 8016 | 5.75 h | 17.25 h (16.36 to 18.51) |

The read adds n ordo solves over about 6012 + 668 m games, about ten seconds each (S152's smoke), a few minutes.
The 10+0.2 run is in the day at m up to 8 (under four hours, DEC-155) and at night above; 30+0.6 is a night at m up
to about 9, and at 10 or more needs the owner's word that the machine stays on.

**(f) Abort, void, census and orphans: S152's rules by reference**, each run its own: "The abort rule, every run"
((1) to (7)); "Abort clause (4) as a census" and "The census thresholds" (120 CPU-s in any ten minutes, 240 an
hour), read before anything of the run is opened; "The rule for an anchor that voids a run" over the extension
run alone (at most two extension anchors over the rate, nothing else breached: dropped from the pooled reading;
three or more, or any other breach: void, restart from zero); "The cases the rules above did not cover"; "the
count of every pairing" (now in `combine`, for both runs). **Added**: the stage itself refuses a launch while any
engine under `/home/max/ws/engines/`, chesso snapshot or fastchess is alive (S152's pre-launch check made a
refusal; a belt once S371 has landed). No commit lands between a run's launch and its read; the pins are written
after the last commit.

**(g) Once.** This reading is taken once at each control on the engine of `0178dd8`: not repeated, not extended by
further anchors after it is read, never the better of two. "Not certain on this engine" is a valid, recorded
outcome, and the release is rated by its own gauntlet, pre-registered then. S152's stopping rule said a
re-measurement is "never pooled with this run's games" and "a pass is not re-measured to confirm it"; this step
pools S152's nine with new pairings on the same engine, **decided after S152's interval was seen to miss 3000 by
2.4**, and reads them against **a bar stricter than the one the claim passed** (the interval at two controls, not
the point estimate at one). DEC-385, recorded before the first new game, is what allows it (ruling 7).

## The scripts, written 2026-12-02 21:31 to 21:50 CET (no engine, no fastchess, no ordo run)

- **`adocs/data/S375_pooled.py`**: the modes `gates`, `ready30`, `combine`, `read`, `verdict` and `smoke-split`
  (a smoke, never a reading: one real run split into a claim side and an extension side, which `combine` and
  `read` must give back with every difference from S152's recorded solve 0.0). It imports S152's reader and,
  through it, S267's, unedited; S267's t table stops at 12 degrees of freedom, and the quantiles to 30 are added to
  the imported module in memory, the tabled ones untouched. `--self-test`: 29 cases, synthetic runs in a
  temporary directory, ordo replaced by a star solve computed in Python, gate 4 on synthetic ELF files; **0
  failures, 0.10 CPU-s** (`/usr/bin/time`). **Each refusal the coordinator named was seen failing first**: the
  self-test run on four copies, each with one check removed (a scratch driver outside the tree) -- the rename
  without the gates: 4 cases FAIL; no count of each pairing: 2 FAIL (claim side and extension side); no check of
  the names: 1 FAIL; 30+0.6 without the 10+0.2 pass line: 2 FAIL -- and all 29 pass on the file as written; 0.51
  CPU-s for the four.
- **`adocs/data/S375_reading.sh`**: `check ext`, `ext`, `banner ext`, `read ext`, in `S152_reading.sh`'s form
  (pins, refusals with the watcher's marker, the census-first `read`). `bash -n` only.
- **The tracked edits** are one diff, `.tuning/coord/S375/tracked_edits.diff`, against the files as they stood at
  21:44 (sha256 in the hand-back): `tests/CMakeLists.txt` registers `test_s375_pooled` (fast label); `DEV_MANUAL.md` gains "S375: anchors past
  the nine, and the interval at both controls" before "Watching a rating run"; `adocs/data/README.md` gains rows for
  `S375_select.py`, `S375_ccrl_window_2026-11-28.tsv`, `S375_reading.sh` and `S375_pooled.py`. `git apply --check`
  passed on it; nothing was applied. The coordinator applies it after S152's record commit.

**What of `S152_reading.sh` carries past `0178dd8`.** The `probe` stage does, as it is: it reads no pins, compares
the harness and the engine's sources with HEAD (not with `0178dd8`), pins the bridges' rows of `references.tsv`
(which the manifest commit leaves alone), and needs only S370's ask in `ask_id` and the `options.txt` capture. Two
things to know: it fetches the day's list for A5, which may be computed after November 28 (A5 is an admission gate,
so that is S152's rule as written); and its OUT and checks are named `s152_probe_*` and `.tuning/coord/S152/`. The
`gauntlet` and `second` stages do not carry: they pin `head` to `0178dd8` and `cand_sha256` to the claim's bytes,
refuse `MANIFEST` in the environment and a `references.tsv` of more than ten rows, and require the six incumbents;
S375's runs use `S375_reading.sh`.

**For the coordinator, from writing the stage**: its harness gate compares the text of the argument lines of
`rating.sh`'s fastchess call with `0178dd8`'s, not only the command line as issued. S371 may wrap the line that
starts the call (the gate skips that line), but if it touches any argument line, even to an equivalent, S375's
stage refuses until the gate is restated.

## Tomorrow, in the order the machine takes it

1. **S152's second control** ends, is read by `S152_reading.sh read second`, and its record is committed (the
   coordinator); then `tracked_edits.diff` is applied and committed (`S375_reading.sh` refuses a tracked
   change, as `rating.sh` does).
2. **S370 and S371 land**, each by its own step, before any install (ruling 6): no A/A if each one's fastchess
   command-line diff is clean.
3. **The installs** (compile; `NO_COMPILE` gone), about 30 to 45 minutes for six author binaries and six builds:

```bash
E=/home/max/ws/engines; A=/home/max/ws/chesso/.tuning/coord/S375/anchors
test -e /home/max/ws/chesso/.tuning/coord/NO_COMPILE && echo STOP
# the authors' binaries
install -m 755 $A/counter-3.7/download/counter-3.7-linux-amd64 $E/counter-3.7.bin
install -m 755 $A/marvin-3.5.0/unpacked/marvin_3.5.0_binaries/linux/marvin_64bit_popcnt $E/marvin-3.5.0.bin   # no book.bin, no marvin.ini
install -m 755 $A/drofa-3.1.0/download/Drofa_3.1.0_linux $E/drofa-3.1.0.bin
install -m 755 $A/inanis-1.5.0/unpacked/inanis $E/inanis-1.5.0.bin
install -m 755 $A/amoeba-3.1/unpacked/amoeba-3.1/amoeba $E/amoeba-3.1.bin
install -m 755 $A/monolith-2/download/Monolith-x64-pext $E/monolith-2.bin
# the builds, each in its own directory under $E, its log beside its download
src() { mkdir -p $E/$1 && tar -xzf $A/$1/download/$2 -C $E/$1 --strip-components=1; }
src altair-3.0.0 altair-v3.0.0-source.tar.gz && (cd $E/altair-3.0.0 && make) > $A/altair-3.0.0/build.log 2>&1 \
  && install -m 755 $E/altair-3.0.0/Altair $E/altair-3.0.0.bin
src topple-0.7.5 topple-v0.7.5-source.tar.gz && (cmake -S $E/topple-0.7.5 -B $E/topple-0.7.5/build -DCMAKE_BUILD_TYPE=Release \
  && cmake --build $E/topple-0.7.5/build --target Topple_0.7.5_skylake -j12) > $A/topple-0.7.5/build.log 2>&1 \
  && install -m 755 $E/topple-0.7.5/build/Topple_0.7.5_skylake $E/topple-0.7.5.bin
src pingu-4.0.0 pingu-v4.0.0-source.tar.gz && (cd $E/pingu-4.0.0 && make) > $A/pingu-4.0.0/build.log 2>&1 \
  && install -m 755 $E/pingu-4.0.0/Pingu $E/pingu-4.0.0.bin
src bread-1.6.0 bread-v1.6.0-source.tar.gz && (cmake -S $E/bread-1.6.0 -B $E/bread-1.6.0/build -DCMAKE_BUILD_TYPE=Release \
  && cmake --build $E/bread-1.6.0/build --target bread_engine -j12) > $A/bread-1.6.0/build.log 2>&1 \
  && install -m 755 $E/bread-1.6.0/build/bread_engine_1.6.0 $E/bread-1.6.0.bin
src halogen-8.1 halogen-v8.1-source.tar.gz && (cd $E/halogen-8.1/Halogen/src && make) > $A/halogen-8.1/build.log 2>&1 \
  && install -m 755 $E/halogen-8.1/Halogen/src/Halogen $E/halogen-8.1.bin
src mrbob-1.0.0 mrbob-v1.0.0-source.tar.gz && (cd $E/mrbob-1.0.0/src && make engine) > $A/mrbob-1.0.0/build.log 2>&1 \
  && install -m 755 $E/mrbob-1.0.0/bob $E/mrbob-1.0.0.bin
# each: md5 for the manifest, the name it answers and its whole option list, `quit` only after a pause
# (TOOLCHAIN.md's second safe form; S370's own form once it has landed)
for b in counter-3.7 marvin-3.5.0 drofa-3.1.0 inanis-1.5.0 amoeba-3.1 monolith-2 altair-3.0.0 topple-0.7.5 \
         pingu-4.0.0 bread-1.6.0 halogen-8.1 mrbob-1.0.0; do
  echo "== $b $(md5sum < $E/$b.bin | cut -d' ' -f1)"
  { printf 'uci\n'; sleep 1; printf 'quit\n'; } | timeout -k 1 5 $E/$b.bin | grep -E '^(id name|option name|uciok)'
done
```

   Topple's target is the author's own release target for this CPU's family (`-march=skylake -s`). A build that
   fails, no `uciok` within 5 s, a search-thread option of any name defaulting above 1 (R5.4), or no `Hash` with a
   maximum of 128 or more (R5.5) fails there, is recorded, and is not replaced (the count is fixed). No `book.bin`
   anywhere under `/home/max/ws/engines/` for Marvin.
4. **The smoke of the scripts** (next section), before any probe.
5. **The twelve probes, one at a time**, `S152_reading.sh`'s stage and A0 to A5 unchanged (bridges Leorik 2.4 and
   Weiss 1.1): for each installed candidate `adocs/data/S152_reading.sh check probe "<id name>" <binary> "<list
   name>"`, then the launch line, the watcher (markers `S152-PROBE-RUN-(DONE|FAILED)`, ceiling 3600, the census),
   the banner and `read probe`, the left-over-engine check before each. About 21 minutes each with the start, about
   4 h 10 m for twelve; records `adocs/data/S375_probe_<name>.txt`. A3 reads only `Threads`; step 3 covers other
   names.
6. **The manifest commit for the admitted** (the coordinator's): each admitted anchor's row in `references.tsv` in
   S152's form with its header paragraph, `DEV_MANUAL.md`'s set sentences; DEC-385 recorded before or in it. Then
   `cmake --build build -j12`, and the pins: `printf 'head=%s\nbench=4586026\ncand_sha256=%s\nmanifest_sha256=%s\n'
   "$(git rev-parse --short HEAD)" "$(sha256sum build/src/chesso | cut -d' ' -f1)" "$(sha256sum references.tsv |
   cut -d' ' -f1)" > .tuning/coord/S375/pins.env`. With fewer than three admitted, nothing below is played (ruling 4).
7. **The extension at 10+0.2**: `adocs/data/S375_reading.sh check ext 10+0.2` ends `S375-CHECK-OK`; then
   `nohup setsid -w nice -n 10 adocs/data/S375_reading.sh ext 10+0.2 > .tuning/s375_ext_10.console 2>&1 & echo $!`,
   the watcher at once (S152's form: markers `RATING-RUN-(DONE|FAILED)`, the ceiling the check printed, the census
   `.tuning/s375_ext_10.census` logged each minute by `S152_load_census.py log`), then `adocs/data/S375_reading.sh
   banner ext "$OUT" .tuning/s375_ext_10.console` ends `S375-BANNER-OK`.
8. **Its pooled read**, after the marker and before anything of the run is opened: `adocs/data/S375_reading.sh read
   ext "$OUT" .tuning/s375_ext_10.console .tuning/s375_ext_10.census`; its last line is `S375-CERTAIN-AT 10+0.2:
   yes|no`, followed on a no by `S375-VERDICT: not certain on this engine`.
9. **Only on a yes, the extension at 30+0.6**: `adocs/data/S375_reading.sh check ext 30+0.6 "$OUT10" <S152's
   second-control OUT>`, then the same launch, watcher, banner and `read`, which ends with the verdict.

## To smoke after the match (each refuses or passes without a game unless said)

```bash
cd /home/max/ws/chesso
# 1. the suite's new test, after tracked_edits.diff is applied
ctest --test-dir build -R test_s375_pooled --output-on-failure
# 2. gate 4 on the real binaries, after the first commit and the rebuild: the first real proof that a rebuild
#    differs only in its stamp and build id (expected, not yet shown)
python3 -I adocs/data/S375_pooled.py gates --ref .tuning/coord/S375/engine/chesso-0178dd8-native \
  --new build/src/chesso --old-sha 0178dd8 --new-sha "$(git rev-parse --short HEAD)"      # S375-GATE4-OK
# 3. the stage's refusals, then its check: no pins file; 30+0.6 before any 10+0.2 pass
adocs/data/S375_reading.sh check ext 10+0.2                                               # refused: no pins file
adocs/data/S375_reading.sh check ext 30+0.6 .tuning/coord/S375 <S152's second-control OUT>   # refused: 30+0.6, no S375_VALID.txt
# 4. the pooled sweep with ordo, end to end, on the claim's own games split in two (no game played; ~9 ordo
#    solves of about ten seconds): every pooled solve must equal S152's recorded one, each difference +0.00
git show 0178dd8:references.tsv > .tuning/coord/S375/smoke_claim_manifest.tsv
python3 -I adocs/data/S375_pooled.py smoke-split --claim-dir .tuning/s152_gauntlet_20261202_133616 \
  --claim-manifest .tuning/coord/S375/smoke_claim_manifest.tsv --n-ext 3 --out .tuning/coord/S375/smoke_split
P=.tuning/coord/S375/smoke_split
nice -n 19 python3 -I adocs/data/S375_pooled.py combine --claim-dir $P/claim --claim-manifest $P/claim_manifest.tsv \
  --ext-dir $P/ext --ext-manifest $P/ext_manifest.tsv \
  --page .tuning/s152_gauntlet_20261202_133616/ccrl_list.html --out $P/pooled
python3 -I adocs/data/S375_pooled.py read --pooled $P/pooled --claim-dir .tuning/s152_gauntlet_20261202_133616 --tc 10+0.2
# 5. after the pins: the full check, which builds nothing but benches chesso and asks every new anchor its name
adocs/data/S375_reading.sh check ext 10+0.2                                               # S375-CHECK-OK
```

Smoke 4's R and h over the split are S152's nine read again, 3034.87 and 37.32 if the sweep is `rating.sh`'s; its
`S375-CERTAIN-AT` line is a smoke's and is not a reading of anything.

## Smoked, installed and smoked again, 2026-12-03 08:42 to 08:58 CET (the implementing agent; no probe played)

Resumed in `plan_current/` at HEAD `77e5fe7`, no match playing, load 0.66 at 08:42. Since the hand-back:
`f75e546` (S152's record; DEC-384 to DEC-386: **DEC-385 is the decision this step rests on**), `42378ca` (S370:
`identify()` and the probe stage's `ask_id` send `quit` only after `uciok`), `7cd7560` (this step's scripts and
tracked edits), `18013e3` (S376: the census is read against the run's `run pids`, its start and its end, or
refused), `77e5fe7` (DEC-387, another step's).

**DEC-385 (6) differs from this file's "Tomorrow" list on one point, and DEC-385 rules**: S371 lands *after*
S375's last run, followed by a 1000-game A/A; until then every launch is preceded by the orphan check. The list
below is read with that correction.

**S376's patch to `S375_reading.sh`, re-read whole: it agrees with the design.** `read` takes the run's `run pids`
from `preflight.txt` (written by the stage just before `launched`: the stage's own PID, which `rating.sh` keeps
through the `exec`, and the forking `setsid` when there is one), the run's end from `games.pgn`'s last write, and
passes `--run-start`, `--run-end` and each `--run-pid` to `S152_load_census.py read`; a run without the line, or
without `games.pgn`, is refused before the census. S152's two run directories have no `run pids` line and are never
re-censused: `S375_pooled.py combine` reaches them only through the `S152_LOAD.txt` each already holds
(`S152-LOAD: STANDS`, read 2026-12-02 and 2026-12-03), checked by its last line. Both directories meet the stages'
preconditions (`S152_VALID.txt` naming themselves, `S152_LOAD.txt` standing, the claim's page by sha256
`3f10ed0a...`, the second's `claim` line naming the claim's OUT, its `tc 30+0.6`).

**Three changes to this step's own files, uncommitted, for the coordinator to commit** (each a tracked file of
this step, none pinned by another stage):

- `adocs/data/S375_reading.sh` was committed without its execute bit (mode 100644): run as written it answers
  `Permission denied`. `chmod 755`. The smoke below ran it as `bash adocs/data/S375_reading.sh`.
- Its `ask_id` paused a fixed second before `quit`; it now asks exactly as S370 landed it in `rating.sh` and
  `S152_reading.sh` (`uci_answer`, `quit` once `uciok` is in the answer), so the stage refuses what `rating.sh`
  would, and both callers refuse when no scratch directory can be made.
- `S375_pooled.py read` now prints DEC-385 (2)'s sentence beside its figure: "coverage: the anchors were extended
  because the first interval missed 3000, so this interval covers less than its nominal 95 %; no correction is
  applied (DEC-385 (2))". Its self-test still reads 29 cases, 0 failures, and the four mutants still fail as before.

### The smoke, the five commands of "To smoke after the match"

1. `ctest --test-dir build -R test_s375_pooled --output-on-failure`: 1 of 1 passed, 0.07 s.
2. **Gate 4 on a real rebuild, shown for the first time.** `build/src/chesso` answered `Chesso 18013e3-dirty native`
   (a dirty build of an earlier commit), so the main build was rebuilt at the clean HEAD first (`cmake --build build
   -j12`, 5.6 s; log `.tuning/coord/S375/smoke_rebuild.log`): `Chesso 77e5fe7 native`, sha256 `35b0b937...`. Then
   `python3 -I adocs/data/S375_pooled.py gates --ref .tuning/coord/S375/engine/chesso-0178dd8-native --new
   build/src/chesso --old-sha 0178dd8 --new-sha 77e5fe7`: **27 bytes differ, all inside the one occurrence of the
   stamp (7) and the build id (20); `S375-GATE4-OK`**, 0.07 CPU-s (`cmp -l` counts the same 27). A rehearsal: the
   gates run again on the binary of the extension's own HEAD.
3. `bash adocs/data/S375_reading.sh check ext 10+0.2` refused, `S375-CHECK-FAILED: S375 no pins file ...`; `bash
   adocs/data/S375_reading.sh check ext 30+0.6 .tuning/coord/S375 .tuning/s152_second_20261202_175610` refused,
   `S375-CHECK-FAILED: S375 30+0.6 refused: REFUSED: ... has no S375_VALID.txt: the 10+0.2 extension was not read
   valid`. Both before anything else of the stage ran.
4. **The pooled sweep end to end with ordo on the claim's own games**: `smoke-split` of
   `.tuning/s152_gauntlet_20261202_133616` into a six-anchor claim side (4008 games) and a three-anchor extension
   side (2004 games, Weiss 1.1, FabChess 1.16, Stash v30.0, renamed `chesso-abcdef0`), then `combine` (9 ordo solves,
   5.8 s wall) and `read`: **R 3034.87 over 9 anchors, h 37.32, every one of the nine differences from S152's
   recorded solves +0.00**, ordo tables and PGN agreeing, every pairing 668; last line `S375-CERTAIN-AT 10+0.2: no
   R 3034.87 - h 37.32 = 2997.55 against 3000, n 9` -- a smoke's line, the claim's own games read again, not a
   reading. Records under `.tuning/coord/S375/smoke/` (`4a_split.txt`, `4b_combine.txt`, `4c_read.txt`).
5. The full check, rehearsed with temporary pins (`head=77e5fe7`, the rebuilt binary, today's `references.tsv`),
   which were moved to `.tuning/coord/S375/smoke/pins.env.rehearsal` at once after: every gate passed in the stage
   itself (gate 1 no source difference since `0178dd8`; gate 2 the cache lines, `/usr/bin/c++` g++ 13.3.0, `id name
   Chesso 77e5fe7 native`; gate 3 bench 4586026; gate 4 as in 2), `S375-GATES-OK chesso-77e5fe7 35b0b937...`, and
   then the refusal the manifest owes today, `0 admitted anchor(s): fewer than three, no run` (ruling 4); 1.5 CPU-s.
   Nothing was refused that should not have been, and no figure differed.

### The installs (08:44 to 08:46), by "Tomorrow", step 3

The 21 downloads re-checked against `fetch_log.txt` first: 21 of 21 sha256 equal. `NO_COMPILE` absent; no target
name taken under `/home/max/ws/engines/`. Log `.tuning/coord/S375/install.log`, each build's log beside its download.

| # | candidate | list | kind | installed as, md5 | `id name` | threads / Hash / own book | smoke, 8 games | probing |
|---|---|---|---|---|---|---|---|---|
| 1 | Altair 3.0.0 | 2999 | built, `make`, 8.2 s | `altair-3.0.0.bin`, `14f20a5e008fb1491c43bfb6e152f958` | `Altair` | Threads 1 (max 1024) / max 1024 / no book option | clean | yes |
| 2 | Counter 3.7 | 3003 | author's binary | `counter-3.7.bin`, `964704c074e52bcb51298dcfee564dfc` | `Counter 3.7` | Threads 1 (max 12) / max 65536 / none | clean | yes |
| 3 | Marvin 3.5.0 | 2996 | author's binary | `marvin-3.5.0.bin`, `ccca3bd706588954dd0484e3ee46b42b` | `Marvin 3.5.0` | Threads 1 (max 512) / max 131072 / `OwnBook` true, no `book.bin` installed | clean | yes |
| 4 | Topple 0.7.5 | 3004 | built, CMake `Topple_0.7.5_skylake`, 3.7 s | `topple-0.7.5.bin`, `0979104b75f70dd98408bcb8e498df10` | `Topple 0.7.5` | Threads 1 (max 256) / max 131072 / none | clean | yes |
| 5 | Drofa 3.1.0 | 2995 | author's binary | `drofa-3.1.0.bin`, `dbf7a9b07d20ad6698f81178d7ad971e` | `Drofa 3.1.0` | Threads 1 (max 172) / max 65536 / `OwnBook` false | clean | yes |
| 6 | Pingu 4.0.0 | 2994 | built, `make`, 7.6 s | `pingu-4.0.0.bin`, `d8e2236d1a88378d54f81b9f282cc743` | `Pingu 4.0.0`, printed twice | no thread option / max 8192 / none | clean | yes |
| 7 | Inanis 1.5.0 | 2994 | author's binary | `inanis-1.5.0.bin`, `6c09f3a6907e0b8993d8ef03d932c5b6` | `Inanis 1.5.0` | Threads 1 (max 1024) / max 1048576 / none | clean | yes |
| 8 | Amoeba 3.1 | 2992 | author's binary | `amoeba-3.1.bin`, `94d633c84911a609587dcad8694ac786` | `Amoeba 3.1.l64p-l` | Threads 1 (max 256) / max 65536 / none; `Affinity` `0:0` (below) | clean | yes |
| 9 | Bread 1.6.0 | 3008 | built, CMake `bread_engine`, 4.7 s | `bread-1.6.0.bin`, `f32547930988a53b0bdccc16b1dc1a48` | `Bread Engine 1.6.0` | Threads 1 (max 1) / max 4096 / none | clean | yes |
| 10 | Halogen 8.1 | 3008 | build **failed** | -- | -- | -- | -- | **refused, R5.2** |
| 11 | Mr Bob 1.0.0 | 2990 | build **failed** | -- | -- | -- | -- | **refused, R5.2** |
| 12 | Monolith 2 | 3012 | author's binary | `monolith-2.bin`, `192e0049d7a83a9a0e9d3fdf8c36cb61` | `Monolith 2` | Threads 1 (max 256), `SMP` an algorithm / max 65536 / `OwnBook` true, no `Monolith.bin` exists |  clean | yes |

**Two builds fail, R5.2, refused and not repaired**: Halogen 8.1 (`BitBoardDefine.h: 'uint64_t' was not declared`)
and Mr Bob 1.0.0 (`main.cpp: 'strcmp' was not declared`), each a header gcc 13's library no longer pulls in, as
Invictus r382's was for S152. Their unpacked trees stay under `/home/max/ws/engines/` (removal is the owner's,
DEC-383 (7)). Build trees: Altair 904 KB, Topple 4.4 MB, Pingu 5.1 MB, Bread 63 MB, Halogen 916 KB, Mr Bob 404 KB:
75 MB in all; free space 6.7 GB after.

**Each installed binary asked as `rating.sh`'s `identify()` asks since S370** (a copy of its `uci_answer`, outside the
tree), its whole option list read and saved as `.tuning/coord/S375/anchors/<name>/uci_answer.txt`; the orphan check
printed nothing before and after. R5.4 read on every option that could set search threads: none defaults above 1;
Monolith's `SMP` is a combo of algorithms (`SHT`, `ABDADA`), not a count; Pingu has no thread option. R5.5: every
`Hash` maximum is 1024 or more. **Own books**: Marvin 3.5.0 and Monolith 2 default `OwnBook` to true; Marvin's
`book.bin` and Monolith's `Monolith.bin` are nowhere under `/home/max/ws/engines/` (Monolith's release ships none), so
neither has a book to play from; Drofa's `OwnBook` defaults to false. **Amoeba 3.1's `Affinity` option defaults to
`0:0`**: started by hand on one 3- and one 4-second search, one of its threads is pinned to CPU 11 and accrued no
CPU time, while the searching thread (all of the process's CPU time, 2 s of it at 2 s) is allowed every CPU 0-11
(`.tuning/coord/S375/smoke/affinity/`). Recorded; A4 measures it in the probe.

**The smoke games** (`.tuning/coord/S375/smoke_games.sh`, outside the tree): each installed candidate, one at a time,
8 games against Leorik 2.4 and Weiss 1.1 with the probe stage's own fastchess arguments and 2 rounds in place of
100, the orphan check before and after each; read for the harness only (fastchess's status, the PGN's games, the
terminations, the log's broken-instrument lines, forfeits), never for a score. Summary
`.tuning/coord/S375/smoke/games/summary.txt`:

```
# S375 install smoke, started 2026-12-03 08:47:57 CET
altair-3.0.0   Altair                 fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  48s  orphans-after []
counter-3.7    Counter 3.7            fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  62s  orphans-after []
marvin-3.5.0   Marvin 3.5.0           fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  46s  orphans-after []
topple-0.7.5   Topple 0.7.5           fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  87s  orphans-after []
drofa-3.1.0    Drofa 3.1.0            fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  72s  orphans-after []
pingu-4.0.0    Pingu 4.0.0            fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  55s  orphans-after []
inanis-1.5.0   Inanis 1.5.0           fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  45s  orphans-after []
amoeba-3.1     Amoeba 3.1.l64p-l      fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  67s  orphans-after []
bread-1.6.0    Bread Engine 1.6.0     fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  63s  orphans-after []
monolith-2     Monolith 2             fastchess 0  games 8  outside-three 0  broken-lines 0  forfeits 0  61s  orphans-after []
S375-SMOKE-GAMES-DONE 2026-12-03 08:58:03 CET
```

Every candidate: fastchess exited 0, 8 games, every termination `adjudication` or `normal`, no log line for a
disconnect, stall, illegal move or crash, no forfeit, the orphan check empty before and after. fastchess's console
carries only its two PV warnings (`PV continues after threefold repetition` or `after fifty`) and a few `Bestmove does
not match beginning of last PV` (Drofa, Pingu, Bread games), none `Illegal PV move`. 8 games hold no promotion count
worth reading: Amoeba 3.1's promotions are A1's question in its probe. **Ten candidates go to the probes; two are
refused at the install.**


### What leaves the machine, stage by stage (read from the code at `77e5fe7`)

- **The installs** (done): nothing. The downloads were on disk from 2026-12-02 and re-checked by sha256; no build
  file fetches (Topple's, Bread's, Altair's and Pingu's logs name no download), and none needed the network.
- **`S152_reading.sh check probe` and `probe`**: one GET of `https://computerchess.org.uk/ccrl/404/rating_list_all.html`
  by `curl -sSL --fail --max-time 120`, curl's own client string (`curl/8.5.0`), which names nobody -- and only when
  `.tuning/coord/S152/list/ccrl_<today>.html` is absent, so once a day. `tools/ccrl_rating.py --cache` then reads a
  copy of that page that exists and is over 1 MB (the stage checks both before), and its `fetch()` sends nothing when
  the cache exists and is not empty. `read probe` (`S152_probe.py`) only calls `find()` on the saved page's text. The
  engines and fastchess make no request.
- **`S375_reading.sh check ext` and `ext`**: nothing. The claim's page is copied into the OUT, its sha256 checked
  against `3f10ed0a...`, before `rating.sh` starts; `rating.sh`'s `tools/ccrl_rating.py --cache
  "$outdir/ccrl_list.html"` finds it and sends nothing. **No stage of S375 reaches `ccrl_rating.py`'s own request**
  (its client string names the project, S355): the only path to it is an absent or empty cache, and each stage
  refuses before that.
- **`S375_reading.sh read`**: nothing (the census, `S375_pooled.py`, which only calls `find()` on the page's text,
  and ordo).

### The probes, for the coordinator to launch

`S152_reading.sh`'s probe stage carries past `0178dd8` as it is (it pins no head; S370's ask is in it; S376's `run
pids` line too). The command sheet, one block per installed candidate in the selection's order, is
`.tuning/coord/S375/probe_commands.sh` (not a script to run whole: one block, one candidate, at a time): the orphan
check; `check probe` (`S152-CHECK-OK probe`); the detached launch `nohup setsid -w nice -n 10
adocs/data/S152_reading.sh probe "<id name>" <binary> "<list name>" > .tuning/s375_probe_<name>.console 2>&1 & echo
$!`; S152's watcher at once (markers `S152-PROBE-RUN-(DONE|FAILED)`, ceiling 3600 s, the load log and the census
`.tuning/s375_probe_<name>.census` each minute); the banner (`S152-BANNER-OK probe`); and after the marker, before
anything of the run is opened, `read probe` into `adocs/data/S375_probe_<name>.txt`, its command at the head and its
status at the foot. The OUT is `.tuning/s152_probe_<id name, non-alphanumerics as _>_<YYYYmmdd_HHMMSS>`. Each probe is
400 games, 17.2 minutes at the claim's 1393.7 games an hour and 18.5 to 20.5 as S152's four full probes ran, about 21
with the start; the stage waits up to ten minutes for a load under 3.00 first.

**What `read probe` prints.** `S152-LOAD: STANDS` first, or the census's `VOID`/`REFUSED` line and `S152-READ-VOID
probe <OUT>: abort clause (4) ...` (exit 1): the machine's fault, played again. Then, on `S152-PROBE-RUN-DONE OK`, the
A0 to A5 clauses, `ok` or `FAIL` each, and **`S152-PROBE ADMIT <id name>`** (exit 0) or **`S152-PROBE REJECT <id
name>`** (exit 1). On `S152-PROBE-RUN-DONE INVALID` or `-FAILED`: `S152-READ-VOID probe <OUT>: <the marker>` and up
to five log lines naming the void's cause (exit 1) -- **a void the candidate caused is a rejection under A1 and is not
replayed (DEC-383 (3), DEC-385 (3)); a void a bridge caused is played again once, and a bridge that voids twice is
replaced by the next of Leorik 2.4, Weiss 1.1, Blunder 8.5.5, Leorik 2.1, Blunder 7.1.0**.

**After the last probe**: `grep -h '^S152-PROBE ADMIT' adocs/data/S375_probe_*.txt` is the admitted list, and
`python3 -I .tuning/coord/S375/make_manifest_diff.py` writes `.tuning/coord/S375/references_admitted.diff` from it
(prints its sha256; `git apply --check` it). **The manifest commit contains**: that diff -- a header paragraph before
`references.tsv`'s column line (the admitted with their list ratings, how each was built or fetched, the licences,
and the own-book, name and thread notes that apply) and one row per admitted anchor in list-rating order, the rows
the installs read (name answered, binary, list name, source, tag, md5); `DEV_MANUAL.md`'s set sentences; the probe
records `adocs/data/S375_probe_*.txt` with their rows in `adocs/data/README.md`; this step file's record. With fewer than three admitted the diff is
still written and the extension is not played (ruling 4). The pins after it: `cmake --build build -j12`, then
`printf 'head=%s\nbench=4586026\ncand_sha256=%s\nmanifest_sha256=%s\n' "$(git rev-parse --short HEAD)" "$(sha256sum
build/src/chesso | cut -d' ' -f1)" "$(sha256sum references.tsv | cut -d' ' -f1)" > .tuning/coord/S375/pins.env`.

**S370's leftover check between two probes** (the coordinator's, for S370): `adocs/data/S152_reading.sh check probe
delta /home/max/ws/chesso/.tuning/coord/S370/evidence/tmp/chesso-rating-smoke.XxoM3X/engine_delta "Asymptote 0.8"`.
It disturbs nothing of S375's: it writes only `.tuning/coord/S152/check_probe_delta_<stamp>/`, reads the day's cached
page (or fetches it, once, as the first `check probe` would), reads no pins, and touches nothing under
`.tuning/coord/S375/`. It starts the stub, Leorik 2.4 and Weiss 1.1 for about a second each to ask their names, so
it runs between two probes, never while one plays (a census would count them, and the orphan check before the next
launch would see any left alive).

## The probes, 2026-12-03 09:08 to 12:42 (launched, watched and read by the coordinator)

Recorded by the implementing agent at 12:44 to 13:05 from the ten records `adocs/data/S375_probe_<slug>.txt` and the
probes' run directories `.tuning/s152_probe_*_20261203_*` (launched: `preflight.txt`'s `launched` line; end:
`games.pgn`'s last write), every figure re-read from them; the chain's own log is
`.tuning/coord/S375/probe_chain.log`. Each probe: `S152_reading.sh probe` unchanged at HEAD `8c3cd75`, bridges
Leorik 2.4 and Weiss 1.1, chesso absent, 400 games at 10+0.2, Hash 128, concurrency 12, one at a time from
`.tuning/coord/S375/probe_commands.sh`, its watcher and census armed at launch, `run pids` and the banner checked
(`S152-BANNER-OK ... head 8c3cd75` each). **Every census read `S152-LOAD: STANDS`**, and the orphan check printed
nothing before each launch and after each marker (the coordinator's).

| # | candidate (list) | OUT `.tuning/s152_probe_..._20261203_` | launched | last game | verdict | A4 CPU | A5 solve (Leorik 2.4 / Weiss 1.1), off the list |
|---|---|---|---|---|---|---|---|
| 1 | Altair 3.0.0 (2999) | `Altair_..._090857` | 09:08:58 | 09:28:21 | **ADMIT** | 0.533 | 2931.4 (2927.9 / 2934.8), -67.6 |
| 2 | Counter 3.7 (3003) | `Counter_3.7_..._092903` | 09:29:34, 30 s load wait | 09:49:00 | **ADMIT** | 0.558 | 3009.6 (3005.8 / 3013.4), +6.6 |
| 3 | Marvin 3.5.0 (2996) | `Marvin_3.5.0_..._095009` | 09:50:10 | 10:10:33 | **ADMIT** | 0.586 | 3004.6 (3039.8 / 2969.3), +8.6 |
| 4 | Topple 0.7.5 (3004) | `Topple_0.7.5_..._101115` | 10:12:01, 45 s | 10:32:12 | **ADMIT** | 0.548 | 2983.3 (2967.3 / 2999.3), -20.7 |
| 5 | Drofa 3.1.0 (2995) | `Drofa_3.1.0_..._103321` | 10:33:22 | 10:53:32 | **ADMIT** | 0.576 | 3054.4 (3055.5 / 3053.3), +59.4 |
| 6 | Pingu 4.0.0 (2994) | `Pingu_4.0.0_..._105427` | 10:54:43, 15 s | 11:15:54 | **REJECT, A1** (its own void) | -- | not read |
| 7 | Inanis 1.5.0 (2994) | `Inanis_1.5.0_..._111658` | 11:16:59 | 11:36:37 | **ADMIT** | 0.515 | 3005.2 (3016.3 / 2994.1), +11.2 |
| 8 | Amoeba 3.1 (2992) | `Amoeba_3.1.l64p_l_..._113803` | 11:38:04 | 11:58:58 | **REJECT, A1** (its own void) | -- | not read |
| 9 | Bread 1.6.0 (3008) | `Bread_Engine_1.6.0_..._120028` | 12:00:29 | 12:21:21 | **ADMIT** | 0.549 | 2943.4 (2903.3 / 2983.4), -64.6 |
| 10 | Monolith 2 (3012) | `Monolith_2_..._122234` | 12:22:35 | 12:41:37 | **REJECT, A2** | 0.544 | 3068.4 (3080.5 / 3056.3), +56.4 |

Each of the seven admitted: A2 0 time forfeits, A3 400 games, 200 against each bridge, Threads default 1 and the
Hash maximum the install read. Each probe took 19.0 to 21.2 minutes from launch to its last game.

**The three rejections**, each by the rule as written:

- **Pingu 4.0.0**: `S152-PROBE-RUN-DONE INVALID`. 54 of its 400 games ended `[Termination "abandoned"]`; the log's
  108 lines matching the void pattern are 54 `Engine Pingu 4.0.0 stalls` and 54 `Game <n> between ... stalled /
  disconnected`, every one a game of Pingu's (34 against Leorik 2.4, 20 against Weiss 1.1); no bridge stalled.
  **The coordinator's ruling: the candidate's own void, rejected under A1, not replayed** (DEC-383 (3), DEC-385
  (3)). Its 8 smoke games at the install were clean.
- **Amoeba 3.1**: `S152-PROBE-RUN-DONE INVALID`. 27 of its 400 games ended `[Termination "illegal move"]`, and the
  log's 27 matching lines are each `Warning; Illegal move <move> played by Amoeba 3.1.l64p-l`, a promotion with an
  uppercase piece letter (21 to Q, 4 to R, 1 to B, 1 to N; `a2a1R`, `c7c8Q`, ...): Amoeba 3.4's habit, which
  voided its probe for S152. **The coordinator's ruling: its own void, rejected under A1, not replayed.** Ruling 1
  of 2026-12-02 kept it at the price of one probe, and that is what it cost.
- **Monolith 2**: the run clean and read whole; **A2 FAIL**, 2 time forfeits in its 400 games, both against Weiss
  1.1, overruns 121 and 135 ms (`forfeits.txt`): 0.50 % of its games, under DEC-075's 1.0 % and over A2's none.
  Every other clause held. `S152-PROBE REJECT Monolith 2`.

The chain stopped after each of the two voids for the coordinator's ruling and was resumed at the next block; no
block was launched twice (`probe_chain.log`).

**What the records say beside the verdicts**, for the manifest and the extension:

- Two admitted anchors answer names other than their list names: Altair 3.0.0 answers `Altair`, Bread 1.6.0
  `Bread Engine 1.6.0`. The rows carry both, as Nawito's and FabChess's do.
- Warnings fastchess logged naming the candidates, none ending a game and none matching the void pattern: Bread
  1.6.0 791 and Drofa 3.1.0 71 `Bestmove does not match beginning of last PV`; Counter 3.7, Inanis 1.5.0 and Topple
  0.7.5 PV-past-a-rule warnings, which the trimmer counts. No `Illegal PV move` from any (Nawito's 14787 in S152's
  claim were that kind). Bread's will be the largest such count in the extension's report.
- CPU over age: at most 0.586 (Marvin 3.5.0), against A4's 0.80.
- Off the list by A5: Altair 3.0.0 -67.6, Bread 1.6.0 -64.6 and Drofa 3.1.0 +59.4 are the furthest, all inside
  the gate's 100, which admits a defect of 100 about half the time and is no calibration (S152).

**What the extension now is.** Seven new anchors, 2994 to 3008: Inanis 1.5.0, Drofa 3.1.0, Marvin 3.5.0, Altair
3.0.0, Counter 3.7, Topple 0.7.5, Bread 1.6.0; three or more, so ruling 4 does not stop it. The pooled reading is
over n = 16. **4676 games a control**: at 10+0.2 3 h 21 m at the claim's 1393.7 games an hour (3.18 to 3.60 h at
1470 to 1299), under DEC-155's four hours, the stage's ceiling 25917 s; at 30+0.6, only on a 10+0.2 pass, 10 h 8 m
at S152's second control's measured 461.7 games an hour (`Total Time: 13:01:19` for 6012), the stage's printed
range 9.5 to 10.8 h, ceiling 77753 s. Resolution, stated before it is read: at n = 16, h is 25.87 at the nine's sd
of 48.55 and 14.92 at S267's 28. The commands, in order, are `.tuning/coord/S375/ext_commands.sh`.

## The extension at 10+0.2, 2026-12-03 12:58 to 16:47 (launched, watched and read by the coordinator)

Recorded by the implementing agent from 16:48 from the run's own files, every figure re-read from them: the run
directory `.tuning/s375_ext_10_0.2_20261203_125817`, the stage's console `.tuning/s375_ext_10.console`, its load log
and census, `.tuning/coord/S375/check_ext_10.txt` and the read's output `.tuning/coord/S375/read_ext_10.txt`.
Nothing of the run was opened before the read.

**The engine and the pins.** HEAD `955e1a3`, the manifest commit (2026-12-03 12:57:42). `pins.env`: `head=955e1a3`,
`bench=4586026`, `cand_sha256=817869a6...b3b0d`, `manifest_sha256=f9fd3899...d445b`. `check ext 10+0.2` at 12:58:02
ended `S375-CHECK-OK`. The run's own gates (`S375_gates.txt`, its preflight): gate 1, no difference from `0178dd8`
under `src/`, `cmake/` or `CMakeLists.txt`; gate 2, the claim's build configuration, `/usr/bin/c++` g++ 13.3.0,
`id name Chesso 955e1a3 native`; gate 3, bench 4586026; gate 4, **27 bytes differ from the preserved claim binary,
all inside the stamp (`0178dd8` -> `955e1a3`) and the build id**; `S375-GATES-OK chesso-955e1a3 817869a6...`.

**The run.** The stage started 12:58:17, load 0.96, no wait; `run pids 148424 148422`; launched 12:58:20.
`rating.sh` rated at 10+0.2, Hash 128, concurrency 12 of 12, 334 rounds, `MANIFEST` the seven rows HEAD's
`references.tsv` adds to `0178dd8`'s (Inanis 1.5.0, Drofa 3.1.0, Marvin 3.5.0, Altair, Counter 3.7, Topple 0.7.5,
Bread Engine 1.6.0), 4676 games, `8moves_v3.pgn`, the claim's page in the OUT so nothing was fetched. Last game
written 16:46:12; `RATING-RUN-DONE rated OK` at 16:46:20; the watcher exited 0, and the orphan check printed nothing
before or after (the coordinator's). **fastchess's Total Time 03:47:55, 1231.0 games an hour**: the stage's range
was 3.2 to 3.6 h and the price 3 h 21 m at the claim's 1393.7; this run was 12 % slower, every pairing near the
mark (1030 of its games ended normally, 22 %, against 959 of the claim's 6012, 16 %). Terminations: 3646
adjudication, 1030 normal, none outside the three; log lines for a disconnect, stall, illegal move or crash: 0;
time forfeits 0 for each of the eight engines.

**The census: STANDS** (`S375_LOAD.txt`): 228 blocks over 13638 s, the first 2 s after the first game and the last 31
s before the end, every block logged against process 148422. The largest foreign accrual over the run:
`claude[12449]` 619.3 CPU-s against 909 (240 an hour); in any ten minutes `claude[12449]` 68.4 against 120. The
load log's one-minute load ran near 12 through the run, at most 14.37.

**The read, 16:46:48 to 16:47:07**: `S152-LOAD: STANDS`, then `S375_pooled.py combine` (the claim's 6012 games and the
extension's 4676 in one PGN, `chesso-955e1a3` renamed to `chesso-0178dd8` after `S375-GATES-OK`, 10688 games, the
sweep `rating.sh` issues over all sixteen anchors on the claim's page) and `S375_pooled.py read`: ordo's tables and
the PGN agree, every pairing holds 668 games.

| anchor | list | solve | ordo95 | | anchor | list | solve | ordo95 |
|---|---|---|---|---|---|---|---|---|
| Blunder 7.1.0 | 2388 | 2981.3 | 54.0 | | Stash v30.0 | 3153 | 3000.5 | 23.1 |
| Leorik 2.1 | 2567 | 2952.3 | 35.0 | | Inanis 1.5.0 | 2994 | 3034.7 | 22.4 |
| Blunder 8.5.5 | 2662 | 3083.7 | 37.5 | | Drofa 3.1.0 | 2995 | 3015.5 | 22.2 |
| Nawito 22.07 | 2743 | 3041.0 | 30.2 | | Marvin 3.5.0 | 2996 | 3070.2 | 22.0 |
| Leorik 2.4 | 2829 | 3093.2 | 29.3 | | Altair 3.0.0 | 2999 | 3105.3 | 23.0 |
| Puffin 5.0 | 2978 | 3037.0 | 22.8 | | Counter 3.7 | 3003 | 3041.0 | 23.0 |
| Weiss 1.1 | 2987 | 3046.0 | 24.1 | | Topple 0.7.5 | 3004 | 3071.7 | 21.9 |
| FabChess 1.16 | 3053 | 3079.9 | 22.4 | | Bread 1.6.0 | 3008 | 3077.8 | 22.6 |

**R 3045.69 over n = 16; sd 42.27; h 22.52 = t(0.975, 15) 2.1314 x 42.27 / 4; R - h 3023.17; spread 153.0** (Altair
3.0.0's 3105.3 less Leorik 2.1's 2952.3). Re-derived here from the sixteen solves: the same four figures. **The
reader's last line: `S375-CERTAIN-AT 10+0.2: yes  R 3045.69 - h 22.52 = 3023.17 against 3000, n 16`.** Printed with
it, as the reader prints it: "coverage: the anchors were extended because the first interval missed 3000, so this
interval covers less than its nominal 95 %; no correction is applied (DEC-385 (2))".

Beside it and deciding nothing: S152's nine recorded solves against the pooled ones, +0.00 to +0.20 each (the white
advantage and draw rate fitted over 10688 games instead of 6012); the seven new solves average 3059.46 and the nine
3034.99; `rating.sh`'s own sweep over the extension's games alone (its report) is within 0.1 of every pooled new
solve; h_stat 8.07; the fitted line 2790.21 + 0.0882 x list, 3054.7 +/- 23.9 at 3000, 1 - slope 0.912; the mean
over the twelve anchors within 200 of the mark 3056.07; inverse-variance 3050.96 +/- 6.26; Cochran's Q 120.39 on 15,
I-squared 88 %, tau 33.97; random-effects 3047.30 +/- 21.80 (Hartung-Knapp).

**Beside the counts, deciding nothing**: fastchess printed 1544 `Bestmove does not match beginning of last PV`
warnings, Bread Engine 1.6.0 1430, Drofa 3.1.0 109, Topple 0.7.5 5; the trimmer dropped 30155 PV-past-a-rule blocks
(Counter 3.7 15020, Inanis 1.5.0 13631, Topple 0.7.5 1504) and no `Illegal PV move`. None ended a game.

**What stays unread.** Nothing decides the owner's bar yet: it needs 30+0.6 too (DEC-385 (1), (5)). DEC-258 (1)'s
claim is S152's and is not read again; fastchess's own standings table at the foot of the report is not read for
anything.

**What 30+0.6 now is**, tonight: `S375_reading.sh ext 30+0.6 <this OUT> .tuning/s152_second_20261202_175610`
(`ext_commands.sh` blocks 7 to 10), 4676 games against the same seven, pooled with S152's second control (the nine
at 30+0.6, read valid, census standing). Priced 10 h 8 m at S152's second control's 461.7 games an hour; at this
run's ratio to the claim's rate (1231.0 / 1393.7 = 0.883) about 408 games an hour and 11 h 28 m. The stage's ceiling
is 77753 s, 21 h 36 m. Blocks 0 to 2 are run again first if anything is committed after this run: the stage refuses
another HEAD, and the rebuild's stamp and gate 4 are redone on the new binary.

## The extension at 30+0.6, and the verdict, 2026-12-03 20:40 to 2026-12-04 08:12 (launched, watched and read by the coordinator)

Recorded by the implementing agent from 08:13 on 2026-12-04 from the run's own files, every figure re-read from them:
the run directory `.tuning/s375_ext_30_0.6_20261203_204017`, the stage's console `.tuning/s375_ext_30.console`, its
load log and census, and the read's output `.tuning/coord/S375/read_ext_30.txt` (68 lines, `rc=0`). Nothing of the
run was opened before the read.

**The engine and the pins.** HEAD `43bf0c5` (2026-12-03 17:19:14), after this step's 10+0.2 record (`e9a8b19`) and two
commits of S379's, none under `src/`, `cmake/` or `CMakeLists.txt`; the rebuild and the pins were redone for it, as
the stage requires. `pins.env`: `head=43bf0c5`, `bench=4586026`, `cand_sha256=596dd948...f24c3`,
`manifest_sha256=f9fd3899...d445b` (`references.tsv` as `955e1a3` left it). The run's gates: gate 1 no difference
from `0178dd8`; gate 2 the claim's build configuration, `id name Chesso 43bf0c5 native`; gate 3 bench 4586026; gate
4, **27 bytes differ from the preserved claim binary, all inside the stamp (`0178dd8` -> `43bf0c5`) and the build
id**; `S375-GATES-OK chesso-43bf0c5 596dd948...`. The stage's order held before anything else: the 10+0.2 extension's
pass line (`S375_pooled.py ready30`) and S152's second control read valid, its census standing and its `claim` line
naming the claim's OUT.

**The run.** The stage started 20:40:17 and waited 15 s for the load (2.77 at launch); `run pids 25496 25494`;
launched 20:40:35. `rating.sh` rated at 30+0.6, Hash 128, concurrency 12 of 12, 334 rounds, the same seven rows, 4676
games, `8moves_v3.pgn`, the claim's page in the OUT; the claim's side is S152's second control
(`.tuning/s152_second_20261202_175610`, 6012 games of `0178dd8` at 30+0.6). Last game written 08:10:52 on
2026-12-04; `RATING-RUN-DONE rated OK` at 08:11:01. **fastchess's Total Time 11:30:21, 406.4 games an hour**: priced
10 h 8 m at S152's second control's 461.7 and 11 h 28 m at the 10+0.2 run's ratio to the claim's rate; inside the
stage's ceiling of 77753 s. Terminations: 3532 adjudication, 1143 normal, 1 time forfeit, none outside the three;
log lines for a disconnect, stall, illegal move or crash: 0. **One time forfeit: Altair lost to `chesso-43bf0c5`,
overrun 453 ms**, 1 of Altair's 668 games, 0.15 %, under DEC-075's 1.0 %; every other engine 0, chesso 0 of 4676. A
forfeit under the rate is a game result and is read as one (DEC-075); the void-anchor rule was not reached.

**The census: STANDS** (`S375_LOAD.txt`): 690 blocks over 41398 s, the first 13 s before the first game and the last 32
s before the end, every block logged against process 25494. The largest foreign accrual over the run:
`btop[3675437]` 427.8 CPU-s against 2760 (240 an hour); in any ten minutes `ghostty[2835]` 8.1 against 120. The load
log's one-minute load reached 13.20 at most.

**The read, 08:11:29 to 08:11:48**: `S152-LOAD: STANDS`, then `S375_pooled.py combine` (S152's second control's 6012
games and the extension's 4676 in one PGN, `chesso-43bf0c5` renamed to `chesso-0178dd8` after `S375-GATES-OK`, 10688
games, the sweep `rating.sh` issues over all sixteen anchors on the claim's page) and `S375_pooled.py read`: ordo's
tables and the PGN agree, every pairing holds 668 games.

| anchor | list | solve | ordo95 | | anchor | list | solve | ordo95 |
|---|---|---|---|---|---|---|---|---|
| Blunder 7.1.0 | 2388 | 3056.7 | 67.8 | | Stash v30.0 | 3153 | 3011.5 | 22.3 |
| Leorik 2.1 | 2567 | 2980.5 | 37.7 | | Inanis 1.5.0 | 2994 | 3038.0 | 21.0 |
| Blunder 8.5.5 | 2662 | 3065.8 | 34.8 | | Drofa 3.1.0 | 2995 | 3015.6 | 21.3 |
| Nawito 22.07 | 2743 | 3038.3 | 28.0 | | Marvin 3.5.0 | 2996 | 3044.8 | 21.3 |
| Leorik 2.4 | 2829 | 3100.6 | 28.0 | | Altair 3.0.0 | 2999 | 3056.9 | 21.9 |
| Puffin 5.0 | 2978 | 3028.4 | 22.3 | | Counter 3.7 | 3003 | 3044.8 | 21.5 |
| Weiss 1.1 | 2987 | 3059.7 | 22.2 | | Topple 0.7.5 | 3004 | 3063.6 | 22.4 |
| FabChess 1.16 | 3053 | 3050.9 | 23.1 | | Bread 1.6.0 | 3008 | 3053.0 | 21.5 |

**R 3044.32 over n = 16; sd 27.05; h 14.41 = t(0.975, 15) 2.1314 x 27.05 / 4; R - h 3029.91; spread 120.1** (Leorik 2.4's
3100.6 less Leorik 2.1's 2980.5). Re-derived here from the sixteen solves: the same four figures. **The reader's last
lines: `S375-CERTAIN-AT 30+0.6: yes  R 3044.32 - h 14.41 = 3029.91 against 3000, n 16` and `S375-VERDICT: certain
(R - h >= 3000 at 10+0.2 and at 30+0.6)`**, also written to the run's `S375_VERDICT.txt`. Printed with them, as the
reader prints it: "coverage: the anchors were extended because the first interval missed 3000, so this interval
covers less than its nominal 95 %; no correction is applied (DEC-385 (2))".

Beside it and deciding nothing: S152's nine recorded second-control solves against the pooled ones, -0.80 to +0.30
(the white advantage and draw rate fitted over 10688 games instead of 6012); the seven new solves average 3045.24 and
the nine 3043.60; `rating.sh`'s own sweep over the extension's games alone is within 0.1 of every pooled new solve;
h_stat 8.33; the fitted line 3041.97 + 0.0008 x list, 3044.4 +/- 16.9 at 3000, 1 - slope 0.999; the mean over the
twelve anchors within 200 of the mark 3047.32; inverse-variance 3044.07 +/- 6.05; Cochran's Q 52.80 on 15, I-squared
72 %, tau 19.69; random-effects 3044.27 +/- 13.72 (Hartung-Knapp). Beside the counts: 1683 `Bestmove does not match
beginning of last PV` warnings (Bread Engine 1.6.0 1559, Drofa 3.1.0 99, Topple 0.7.5 25) and the trimmer's 34850
PV-past-a-rule blocks (Counter 3.7 15383, Inanis 1.5.0 15367, Topple 0.7.5 4095, chesso 5); no `Illegal PV move`;
none ended a game.

### The verdict (the pre-registration's (a), DEC-385 (1))

**Certain.** R - h is 3023.17 at 10+0.2 (R 3045.69, h 22.52) and 3029.91 at 30+0.6 (R 3044.32, h 14.41), each over the
same sixteen anchors, the claim's nine and the seven this step admitted, on the list page computed 2026-11-28: the
whole 95 % interval of the anchor mean is at or above 3000 at both controls, the owner's bar for a certain rating. It
was read once at each control, as pre-registered ((g)): no anchor is added after it and neither reading is played
again. Its interval covers less than its nominal 95 %, because the set was extended after the claim's interval had
been seen to miss by 2.45; no correction is applied, and the reading says so beside its figure (DEC-385 (2)).

What it does: it meets DEC-385's bar, the first of DEC-384's three conditions for the end of phase one. What it does
not: it does not rewrite S152's claim, which stays DEC-258 (1)'s point estimate at 10+0.2, met; and it does not start
phase two -- phase one still needs its open points closed or moved to phase three by name, the code cleaned up, and
the engine versioned (DEC-384); the release then gets its own gauntlet at both controls (DEC-385, Consequences).

### The accepts, read against the record

- (1) holds: twelve candidates by the rule written first, fetched with URL, bytes, sha256 and licence (2026-12-02).
- (2) holds **as amended by DEC-385 (6)**: each installed by this step's Install procedure and admitted or rejected
  by S152's A0 to A5 unchanged, after S370 (`42378ca`); S371 moved to after this step's last run, with a 1000-game
  A/A, by DEC-385 (6), so "after S371 has landed" no longer applies as written.
- (3) holds: the coordinator ruled the pre-registration on 2026-12-02, and DEC-385 was recorded (`f75e546`) before the
  first probe.
- (4) holds: the bar read once at each control and recorded, **certain**.
- (5) the runs hold: the ten probes and both extensions detached with a terminal marker, a watcher that ended on its
  own and the census, every census standing, the orphan check empty before and after each. The record is this
  commit. **The archive is not yet built**: `.tuning/coord/S375/archive_commands.sh`, run after this commit; the step
  closes after it, its `done:` stamp naming the archive (`.tuning/coord/S375/make_close_diff.py`).

## Closed, 2026-12-04 08:19

The archive (DEC-235): `chesso_S375_extension_2026-12-04.tar.xz`, 66884100 bytes, sha256 `778c2a52992d0a754853c34c2b71a77d098df4df574e8e3d7e4abde265ea4f05`, with its bare-name `.sha256`, in the owner's archive folder, built under `.tuning/` by `.tuning/coord/S375/archive_commands.sh` and checked there and again from inside the folder. Nothing was deleted: every run directory stays where it is. The step moves to `plan_done/`.
