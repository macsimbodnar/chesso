# S406 (b): the readings that hold fifteen units, each with a proposed ruling

Proposed 2026-12-06 by S406's implementer. **Nothing here is decided.** A ruling
that would release a unit is the owner's (DEC-265's question, in S406's step
file), and a unit is released only when every script and link that holds it is
ruled final. "Final" means the reading's output is committed and nothing open
re-runs the script over the raw run, so the raw input may leave the disk once an
archive holds it and `--verify` passes; "kept" means the read stands and the unit
stays on the disk.

The holds are S358's table's, 2026-12-06 13:05, and S406's re-derivation at
19:26 on `ed693f8` (`S358_archive_table.txt`) reads the same ones, 25 reasons
over the fifteen units: 16 a text file tied to the script (by stem, or by a join
of a fixed list of literals) that names the unit, 8 a literal in the script's
code, and one the five symlinks. Twelve of the units are held whole by an
archive and `coord/S263_files` whole but for 15 binaries: for those thirteen the
read is the only thing keeping them off the list, and `--verify`, every archive
read whole, passes on them (the twelve at 18:55:00, `coord/S263_files` under
`--allow-binaries` at 18:56:57, 2026-12-06; `--verify` hashes a unit against the
archives and does not consult its hold). `coord/S101` is not held whole: 9782
files that are not binaries, 317431319 bytes, are in no archive
(`guards_clone/.git` the bulk), so a ruling takes away its hold and nothing
more. `sprt_s124_20261112_060554` keeps the read proposed kept.
Open steps were searched for each script's name (`plan_current/`, `plan_todo/`,
S406's own file apart): only S126 and S372 cite one. That search sees a re-run
only where a step names the script: nine of the scripts below take the run they
read as an argument (`S152_gauntlet_reading.py`, `S267_gauntlet_reading.py`,
`S121_sprt_mate_pvs.py`, `S296_sprt_mate_pvs.py`, `S124_partA_segments.py`,
`S380_causes.py`, `S380_stage.sh`, `S375_reading.sh`, `S335_findings.sh` by its
`DIR`), which DEC-401 (5) puts beyond any search of the tree. The other four
find theirs otherwise: `S258_reread.py` from a fixed list of run names, each
run's directory the `out` line of its tied `{run}_sprt_pairs.txt` (DEC-401 (1)'s
join), and a missing PGN exits 1; `S379_census.py` from three frames' PGN paths
written in its code, and a missing PGN ends it `S379-CENSUS-FAILED`;
`S347_machine_hours.py` by walking every `.tuning/` for pid files (its
`coord/S263_files` and `coord/S101` rows), from `git log`'s result blocks (its
three SPRT rows, no file in those directories opened) and from one literal,
`spsa_s261_20261013_123913`; `S336_records.sh` holds its unit through its record
alone.

| script | the units it holds, bytes on disk | proposed | why |
|---|---|---|---|
| `S347_machine_hours.py` | `.tuning/coord/S101` 1043001344, `.tuning/coord/S263_files` 196071424, `.tuning/spsa_s261_20261013_123913` 183042048, `.tuning/sprt_s136_20261028_003559` 128708608, `.tuning/sprt_s292_20261022_232728` 145539072, `.tuning/sprt_s296_20261027_000443` 113258496 | final | S347 is done and its window closed with S267's gauntlet; it reads file times and start stamps, never a game, and its output, `S347_machine_hours.txt`, is committed. S372, open, reuses its journal method and takes the committed table as its seed, not its inputs. Its read of `coord/S101` is through two process ids under that unit's close folder. A re-run after a removal would not fail on the walked units: `coord/S263_files`'s row (and `coord/S101`'s, were it ever removed) would silently go, the three SPRT rows would print unchanged, and only `spsa_s261`'s would stop it (`FileNotFoundError`). The proposal stays final: the committed table is the reading and S372 seeds from it, and a re-run over removed runs restores them first (DEC-401 (5)) |
| `S258_reread.py` | `.tuning/sprt_s097_v1_20260921_045106` 115494912, `.tuning/sprt_s236_v2_20260923_180311` 234119168 | final | S258 is done; `S258_reread_pairs.txt` is committed; the script refuses to run without the PGNs, so it cannot silently re-read less |
| `S379_census.py` | `.tuning/s152_second_20261202_175610` 234065920, `.tuning/s375_ext_10_0.2_20261203_125817` 142233600, `.tuning/s152_gauntlet_20261202_133616` 185393152 | final | S379 is done; the three frames' readings are committed (`S379_*_reading.txt`); the paths are literals for those three frames, and no open step reads them again |
| `S152_gauntlet_reading.py` | `.tuning/s152_gauntlet_20261202_133616` | final | S152 is done and its claim reading is committed; no open step cites the script |
| `S375_reading.sh` | `.tuning/s152_gauntlet_20261202_133616` | final | S375 is done (DEC-389); its reading is committed; the literal is S152's claim run, read beside S375's extension |
| `S380_causes.py`, `S380_stage.sh` | `.tuning/s380` 229273600 | final, both | S380 is done; its ledger is committed under `adocs/data/` with its sha256; S380's own accepts sent its runs to the archive by DEC-235; `S380_stage.sh` names the folder because it wrote the runs there |
| `S335_findings.sh`, `S336_records.sh` | `.tuning/s335` 146374656 | final, both | the folder is the corpus script's smoke output, made afresh on every run of those scripts; both steps are done and their findings committed |
| `S124_adjudication.py` | `.tuning/sprt_s124_20261112_060554` 154206208 | **kept** | S126, open (`plan_current/`), runs it after its own SPRT "on the run's PGN against part A's baseline", and part A's baseline is this run |
| `S124_partA_segments.py` | the same unit | final | S124 is done; `S124_partA_segments.txt` is committed; nothing open re-reads the two segments |
| `S121_sprt_mate_pvs.py`, `S296_sprt_mate_pvs.py` | `.tuning/sprt_s296_20261027_000443` | final, both | both steps are done; both readings are committed (`S121_sprt_mate_pvs.txt`, `S296_sprt_mate_pvs.txt`) |
| `S267_gauntlet_reading.py` | `.tuning/s267_gauntlet_20261201_070037` 101142528 | final | S267 is done; its reading is committed (DEC-366); no open step cites the script |

**The five links** in `.tuning/coord/S152` that point into
`.tuning/s267_gauntlet_20261201_070037`: proposed **final**. They are S152's
smoke fixtures, four under `smoke/solve_s267/run/` (`fastchess.log`,
`report.txt`, `ccrl_list.html`, `games.pgn`) and one under `smoke/two_over/run/`
(`fastchess.log`); S152 is done, and no test or gate runs those smokes over the
real run. If the unit goes,
the links dangle; they are not removed by this proposal.

## If the owner rules every proposal

Fourteen of the fifteen lose every hold, and at most thirteen can become
candidates. By S406's re-derivation, 2026-12-06 19:26, which holds each unit's reasons to exactly the reads and links above,
twelve then read `archived whole` with every regular file held, A1, 1958645760
bytes: `spsa_s261_20261013_123913`, `sprt_s136_20261028_003559`,
`sprt_s292_20261022_232728`, `sprt_s296_20261027_000443`,
`sprt_s097_v1_20260921_045106`, `sprt_s236_v2_20260923_180311`,
`s152_second_20261202_175610`, `s375_ext_10_0.2_20261203_125817`,
`s152_gauntlet_20261202_133616`, `s380`, `s335` and
`s267_gauntlet_20261201_070037`. `coord/S263_files`, 196071424 bytes, is held
but for 15 binaries (20496472 bytes), so A2, a candidate only under
`--allow-binaries`. `coord/S101`, 1043001344 bytes, would read `archived in
part`: 9782 files that are not binaries, 317431319 bytes, are in no archive,
`guards_clone/.git` the bulk of them, beside 113 binaries
(`S406_trees_rebuilt.md`): it only loses its hold. `sprt_s124_20261112_060554`,
154206208 bytes, stays held by the kept read. The fifteen together: 3351924736 bytes.

**How a ruling takes effect is not built.** The table reads code, not rulings:
a script ruled final still holds its units until the script is changed or the
table learns a list of final readings. S406 proposes that as a step and does
neither.
