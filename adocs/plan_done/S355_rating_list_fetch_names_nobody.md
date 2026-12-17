id:         S355
goal:       no request this tree sends to an outside site names the project, and the rating run learns before its first game whether the list can be read
accepts:    (1) `tools/ccrl_rating.py`'s request carries a generic client string, where at `5a3bfe4` it sends `User-Agent: chesso-S087`; every other place the tree makes an outside request (`git grep` for the fetchers in `tools/`, the scripts and `adocs/data/`) is listed and read the same way; (2) `rating.sh` fetches or validates the list before the first game and refuses to start when the site does not answer and no cache of the day exists, where today it fetches after the games and a failure costs the run; the refusal is seen first against a stubbed fetch; (3) the list's own "Computed on" date is in the report; (4) the fastchess command line is unchanged, shown by a diff, so DEC-143 owes no A/A; (5) `tests/test_rating_script.sh` holds each case, red first; `DEV_MANUAL.md` follows; both gated builds green
touches:    tools/ccrl_rating.py, rating.sh, tests/test_rating_script.sh, DEV_MANUAL.md
excludes:   the anchors, the manifest, the solver
decisions:  DEC-171, DEC-143, DEC-369
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `fa2d6525`'s tree in `chesso-s355`
done:       2026-12-17 -- (1) `tools/ccrl_rating.py` sends `User-Agent: rating-list-reader/1.0`, case 26; every other outside request is listed under "Outside requests" below and names nobody; (2) a rated run reads the list before its banner, today's copy under `.tuning/ccrl/` or the page already in the run directory, fetched when neither is there, read whole by the tool, and refuses before a game, the remedy in the words, when the site does not answer and there is no copy of today's, when the page names no anchor, and when it has no "Computed on" line, cases 27 to 31, seen red first against a fake site on 127.0.0.1; the end reads the run's own copy and fetches nothing, so a run that crosses midnight keeps its list, case 32; (3) the "Computed on" date is on the banner's `list` line and the anchors heading, with `CCRL_LIST_URL` when it is set, case 28; (4) the `fastchess` argv byte-identical to `fa2d6525`'s in both modes, case 21, so DEC-143 owes no A/A; (5) cases 26 to 30 and 32 red on `fa2d6525`, every earlier case green there and now, five mutants each killed by a named case; `DEV_MANUAL.md` follows, `MANUAL.md` checked, no change; the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, no bench; no step filed

## Why

Found by S267's implementer, 2026-12-01. The rating tool's request names the project to the list's site, and it
is sent after the games, so a site that does not answer fails a four-hour run at its end. S267's script works
around both for its own run by fetching first with a plain request (DEC-369 (2)). Filler under DEC-171.

## Work

2026-12-17, 14:37 to 15:00, on `fa2d6525`'s tree in `chesso-s355`. Text and stub runs only: no build, no ctest, no
engine, and no request left the machine. Every fetch in the cases goes to a fake site on 127.0.0.1, which is also
every sandboxed run's proxy, so a request for any other host reaches it as a CONNECT and is refused there.

### Outside requests

`git grep` over `tools/`, the root scripts, `cmake/`, `tests/` and `adocs/data/` for `urllib`, `requests`,
`http.client`, `urlopen`, `curl`, `wget`, `git clone`, `git fetch`, `submodule update`, `FetchContent`,
`ExternalProject` and `User-Agent`. What each sends about us:

- `tools/ccrl_rating.py` `fetch()`: a GET of the CCRL Blitz list. Sent `User-Agent: chesso-S087` until now, the
  only place the tree named itself; now `rating-list-reader/1.0`, a string that says what it is and names nobody.
- `books/fetch_book.sh`: `curl -fsSL` of a book zip from `official-stockfish/books` on GitHub, curl's own client
  string. Names nobody.
- `adocs/data/S152_reading.sh` and `adocs/data/S267_reading.sh`, records: `curl -sSL --fail` of the CCRL list,
  curl's own client string. Names nobody; not edited.
- `adocs/data/S403_fresh_clone.sh`, a record: `git submodule update --init` in a clone, which asks the doctest URL
  in `.gitmodules` on GitHub unless the clone's config points it at a local path, with git's client string. Names
  nobody; not edited.
- Local only: every `git clone` in `adocs/data/` (S374, S403's diagnosis, S407, S422, S440) clones this checkout;
  the `submodule update` lines of `tests/test_gate_script.sh` and of the S083 to S125 screen scripts set the doctest
  URL to a local path first. `tools/mutation_check.py`'s docstring gives a `submodule update --init` recipe for a
  worktree whose config points at the main tree's own doctest; run in a fresh clone it would ask GitHub.
- `cmake/` and the CMake files: no `FetchContent`, no `ExternalProject`.

### The change

`tools/ccrl_rating.py`: the generic client string; a download that cannot be read exits 2 with a sentence where it
was a traceback and exit 1; a download is kept in `--cache` only when the page names every engine asked for, written
through a `.part` and renamed, so neither a challenge page nor half a page is kept as the day's copy; `CCRL_LIST_URL`
replaces the address, for the tests; when it is set, the banner's `list` line names it, so a rating is never
solved on another address unseen. A cache that exists is read as before, so the solve scripts under `adocs/data/`
read their saved pages unchanged.

`rating.sh`, rated mode, after the candidate checks and before the banner: the page is the run directory's
`ccrl_list.html` when one is there (S152's and S267's scripts hand theirs over that way), else today's copy
`.tuning/ccrl/ccrl_list_<date>.html`, fetched by the tool when absent. It must carry "Computed on"; it is copied into
the run directory, and the tool reads the run's copy into `anchors.tsv`. The banner's `list` line carries the date.
The end refuses to run the tool when the run's page is gone, so it can never fetch. A bracket run reads no list.

### Midnight

Settled: the list a run is solved on is the one read before its first game. The day's copy is looked up by name once,
at launch; the end reads the run's own copy and asks the site nothing. A run that starts at 23:50 and ends the next
day therefore solves on the list it started with, and a site that has stopped answering by then cannot cost it.
Case 32 moves the sandbox's day forward and the fake site to 503 while the stub fastchess plays: one request in all,
the run ends `RATING-RUN-DONE rated OK`, solved at the page's 2500.

### Red, green, mutants

Red, the new `tests/test_rating_script.sh` against `fa2d6525`'s `rating.sh` and tool: 22 failures, all in cases 26 to
30 and 32. Case 26's stub caught `header User-agent: chesso-S087`; cases 27, 28 and 30 found the fake site never asked
and fastchess invoked; case 32 found the site asked 0 times before midnight and once after, as `CONNECT
computerchess.org.uk:443` -- the old end fetch, caught by the fake proxy. Case 31 is green on both. Green: `ok`, every
case. Mutants, each run on the whole test:

| mutant | killed by |
|---|---|
| M1 the tool's client string back to `chesso-S087` | 26, 28 |
| M2 the refusal on a site that does not answer turned to an `echo` | 27 |
| M3 the end reads today's copy by the date instead of the run's own | 32: the site asked twice |
| M4 the tool keeps a download before checking the anchors | 30: the page kept as today's |
| M5 the banner's `list` line without `CCRL_LIST_URL` | 28 |

The `fastchess` argv against `fa2d6525`'s `rating.sh`, case 21 with the reference given: 43 arguments in each mode,
`diff` empty in both.

Amended the same day on the coordinator's review: the client string is `rating-list-reader/1.0`, not a browser's,
and the banner names `CCRL_LIST_URL` when it is set. The test, M1 and M4 re-run on it; M5 added, killed by 28.
