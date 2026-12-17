#!/usr/bin/env bash
#
# Smoke test for rating.sh, and a static check on build_release.sh. S177,
# closing 2026-09-03_adversarial-F03.
#
# Six properties. The first is the one that stops F03 recurring: at 1d8cbac
# `./rating.sh --bracket` on a machine without GNU coreutils died at
# `all_cores="$(nproc)"` with exit 127 and printed no marker, because the
# RATING-RUN-* trap was armed 90 lines later. Under the WATCHERS rule a detached
# run that dies with no marker leaves its watcher spinning to the ceiling -- the
# class S167 removed for fastchess.sh.
#
#   1. with no way to count cores on PATH, the script prints exactly one
#      RATING-RUN-FAILED line, naming cores, and exits non-zero
#   2. with a core count and no `ordo`, the one marker names ordo -- which is
#      also the bash 3.2 case: `command -v x || fail` exits before fail runs
#      there, so the check has to be written as an if
#   3. with `ordo` and no GNU `timeout` or `gtimeout`, the one marker names
#      timeout, before any engine is asked anything
#   4. a run that gets past every check and then dies -- fastchess is a stub
#   7. the report is the console through tools/trim_console.py (DEC-235):
#      the "PV continues after" blocks a stub fastchess prints are dropped and
#      counted per rule and engine, "Incomplete mating PV" passes whole, and
#      console.txt beside the report is unfiltered
#      that writes no PGN -- still ends on a terminal marker line
#   5. neither script uses a bare `$(nproc)`, and both parse under `bash -n`
#   6. the gauntlet's resignation is adjudicated two-sided, which is what this
#      script's own comment has claimed since it was written and what the run
#      it feeds depends on: chesso plays three independently scaled
#      evaluations, and under one-sided adjudication the side with the larger
#      scale concedes alone. 514 of 2627 decisive adjudications in the S088
#      rating run were one-sided, 19.6 % (2026-09-10 adversarial F04,
#      DEC-174)
#   8. the candidate is asked what it is (S349, 2026-12-01_adversarial-F02):
#      the banner's candidate line is the binary's `id name`, and fastchess
#      names it `chesso-<its stamp>`, so the PGN carries the commit
#   9. a candidate stamped with an earlier commit than HEAD is refused before
#      fastchess is invoked, the marker naming both shas
#  10. a candidate stamped `-dirty` on a clean tree is refused the same way
#  11. a tree whose only edit is staged is dirty: a `-dirty` candidate plays,
#      the banner counts what is uncommitted, and candidate.diff is saved
#      beside the report with its blob id on the banner
#  12. a candidate that answers another engine's name, a bare `Chesso` with
#      no stamp, or no `id name` at all, is refused
#  13. an untracked note does not let a `-dirty` candidate play: `-dirty` is
#      held to the stamp's own test, `git diff --quiet HEAD`
#  14. a clean candidate on a tree with a tracked edit is refused
#  15. a file changed inside a submodule: a `-dirty` candidate plays, a clean
#      one is refused
#  16. a tune build is refused in a rated run and named `-tune` in a bracket
#  17. a stamp under 7 characters is refused; HEAD's full sha plays
#  18. a candidate that never answers is refused, under a probe limit of
#      `-k 1 5`, in about a second
#  19. an opponent that exits unanswered on a `quit` already in its input,
#      and answers in full when `quit` comes later, is identified
#  20. an opponent that never exits on `quit` is identified from what it
#      printed before the probe's limit ended it
#  21. given a reference rating.sh as the third argument, the fastchess
#      command line is the reference's byte for byte, in both modes
#  22. a fastchess that dies of SIGPIPE, or of SIGTERM, leaves none of its
#      engines running after the run's marker -- one that ignores TERM
#      included -- while a bystander of the engine's name and a watcher, in
#      the run's own process group, live on; the console, the log and the
#      report keep their last lines
#  23. the same two of adocs/data/S152_reading.sh's probe stage
#  24. a candidate whose build/ is not a plain Release build -- another build
#      type, an empty one, extra CMAKE_CXX_FLAGS, SANITIZER or CHESSO_PGO -- is
#      refused before fastchess, the setting named; a plain one plays with its
#      build type and compiler on the banner, and a build/ with no cache reads
#      `unrecorded` there (S361, 2026-12-01_tools_methods-F02)
#  25. a candidate older than a file under src/, cmake/ or CMakeLists.txt is
#      refused, with `cmake --build build --clean-first` in the words (S361)
#  26. tools/ccrl_rating.py's request carries `User-agent: rating-list-reader/1.0`,
#      and nothing that names the project (S355)
#  27. a rated run with no copy of today's list, only yesterday's, and a site
#      that does not answer is refused before a game, the remedy in the words
#  28. a site that answers: the list is fetched once, read before a game, kept
#      as today's copy and the run's page, its "Computed on" on the banner
#      with the CCRL_LIST_URL it was read from
#  29. a second run that day reads today's copy and asks the site nothing
#  30. a page that names no anchor is refused and not kept; a copy of today's
#      with no "Computed on" line is refused by name
#  31. a page already in the run directory is the run's list, the site unasked
#  32. a run that crosses midnight is solved on the page it started with, and
#      the site is asked once in all
#
# 2026-12-17, S355: cases 26 to 30 and 32 were red on fa2d6525's rating.sh
# and tools/ccrl_rating.py -- the request sent `User-agent: chesso-S087`, no
# list was read before a game, and case 32's end asked the fake site's proxy
# for computerchess.org.uk:443 after midnight -- and every other case green
# there; case 31 is how S152's and S267's scripts hand a page over, green
# before and after.
#
# 2026-12-17, S361: case 24 was red on S356's rating.sh, every refusal played
# and no `build` line, and every other case green there; case 25 red on the
# rating.sh of S361's second round, which played the older binary.
#
# 2026-12-17, S371: cases 22 and 23 were red on 1fb4e1ba's two scripts, each
# fake engine found running by its PID after the marker, and every other
# case green there.
#
# 2026-12-02, S370: case 19 is Asymptote 0.8's and Daydreamer 2.0.0-pre2's
# habit, met at S152's install. It was red on 0178dd8's script, which sent
# `uci` and `quit` in one write -- two failures, the run refused before a game
# with "engine_delta printed no 'id name' line within 5s of 'uci'" -- and every
# other case green there; case 20 is Blunder 8.5.5's habit, green before and
# after; case 21 is the diff S370's accept (3) is read from, and runs only
# when asked.
#
# 2026-12-01, S349: the sandbox's commit was set up under "The banner asks git
# for the candidate's commit", which was the behaviour F02 found and no case
# asserted. That behaviour is removed, not dropped silently: cases 8 to 12
# replace it, and each was red on the unchanged script before the fix. Cases
# 13 to 17 come from S349's fast check and were red on S349's first version;
# case 18 was red on the unchanged script, which never probed the candidate.
#
# No game is played. Everything happens in a throwaway directory whose PATH
# holds only the utilities linked in below, so the result does not depend on
# what the machine has installed: nproc, timeout, gtimeout, sysctl and ordo are
# absent until a case adds a stub for one of them.
#
# Usage: test_rating_script.sh <rating.sh> <build_release.sh> [<reference rating.sh>]

set -uo pipefail

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
unset $(git rev-parse --local-env-vars)
# And none of the caller's git configuration (S420): no global and no system
# file, for git here and in every program this starts. DEV_MANUAL.md, "Test".
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

rating_script="${1:?path to rating.sh}"
release_script="${2:?path to build_release.sh}"
reference_script="${3:-}"
failures=0

fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

for script in "$rating_script" "$release_script" ${reference_script:+"$reference_script"}; do
  if [[ ! -r "$script" ]]; then
    echo "FAIL: no script at $script" >&2
    exit 1
  fi
done

tmp="$(mktemp -d "${TMPDIR:-/tmp}/chesso-rating-smoke.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT

mkdir -p "$tmp/stub" "$tmp/build/src" "$tmp/books" "$tmp/tools" "$tmp/out"

# The utilities rating.sh needs up to and through its checks, linked in by name.
for util in bash sh dirname basename date mkdir mktemp cp chmod rm ps awk sed \
            head tr cat tee grep sort uniq git env sleep printf python3 find; do
  path="$(command -v "$util")" || { echo "FAIL: no $util on this machine" >&2; exit 1; }
  ln -s "$path" "$tmp/stub/$util"
done

cp "$rating_script" "$tmp/rating.sh"
chmod +x "$tmp/rating.sh"

# The filter the report is written through, from the tree beside rating.sh.
# The sandbox's PATH is the stub directory alone, which is why python3 is
# linked in above: the tool's shebang finds it there or the pipeline dies.
trim_tool="$(dirname "$rating_script")/tools/trim_console.py"
if [[ ! -r "$trim_tool" ]]; then
  echo "FAIL: no tools/trim_console.py beside $rating_script" >&2
  exit 1
fi
cp "$trim_tool" "$tmp/tools/trim_console.py"
chmod +x "$tmp/tools/trim_console.py"

# The list tool and the forfeit report, from the same tree: a rated run reads
# the list and, past its games, the PGN (cases 21 and 26 to 32).
for tool in ccrl_rating.py forfeit_report.py; do
  if [[ ! -r "$(dirname "$rating_script")/tools/$tool" ]]; then
    echo "FAIL: no tools/$tool beside $rating_script" >&2
    exit 1
  fi
  cp "$(dirname "$rating_script")/tools/$tool" "$tmp/tools/$tool"
  chmod +x "$tmp/tools/$tool"
done

# THE LIST'S SITE IS A FAKE ON 127.0.0.1, AND NOTHING LEAVES THE MACHINE (S355).
# It logs every request it is sent, line and headers, and answers the page in
# site/page.html or 503, as site/mode says. Every sandboxed run points the list
# tool at it through CCRL_LIST_URL, and its proxy at it too: a request for any
# other host -- the real list, from a tool that ignores CCRL_LIST_URL -- reaches
# the fake as a CONNECT, which is logged and refused, and goes no further.
mkdir -p "$tmp/site"
cat > "$tmp/fake_site.py" << 'PY'
import http.server, os, sys
site = sys.argv[1]
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def record(self):
        with open(os.path.join(site, 'requests.log'), 'a') as f:
            f.write('%s %s\n' % (self.command, self.path))
            for key, value in self.headers.items():
                f.write('  %s: %s\n' % (key, value))
    def do_GET(self):
        self.record()
        with open(os.path.join(site, 'mode')) as f:
            mode = f.read().strip()
        if mode != 'page':
            self.send_error(503)
            return
        with open(os.path.join(site, 'page.html'), 'rb') as f:
            body = f.read()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_CONNECT(self):
        self.record()
        self.send_error(403)
server = http.server.HTTPServer(('127.0.0.1', 0), Handler)
with open(os.path.join(site, 'port.part'), 'w') as f:
    f.write(str(server.server_address[1]))
os.rename(os.path.join(site, 'port.part'), os.path.join(site, 'port'))
server.serve_forever()
PY
echo page > "$tmp/site/mode"
python3 -I "$tmp/fake_site.py" "$tmp/site" > /dev/null 2>&1 &
site_pid=$!
trap 'kill "$site_pid" 2> /dev/null; rm -rf "$tmp"' EXIT
for _ in $(seq 100); do
  [[ -s "$tmp/site/port" ]] && break
  sleep 0.05
done
if [[ ! -s "$tmp/site/port" ]]; then
  echo "FAIL: the fake list site on 127.0.0.1 did not start" >&2
  exit 1
fi
site_url="http://127.0.0.1:$(cat "$tmp/site/port")"

# A list page: the "Computed on" line, then one row per CCRL name given.
list_page()
{
  local name
  echo '<html><p>Computed on November 28, 2026 with Bayeselo</p><table>'
  for name in "$@"; do
    printf '<tr><td>1</td><td>%s 64-bit</td><td>2500</td><td>+10</td><td>-10</td><td>668</td></tr>\n' "$name"
  done
  echo '</table></html>'
}
list_page alpha-ccrl bravo-ccrl charlie-ccrl > "$tmp/site/page.html"
asked() { grep -c '^[A-Z]' "$tmp/site/requests.log" 2> /dev/null; }
asked_outside() { grep -c -v -E '^(GET /| )' "$tmp/site/requests.log" 2> /dev/null; }

# The day is a file, so a case can move it past midnight: `date +%F` and
# `date +%Y-%m-%d` read it, every other `date` is the machine's.
real_date="$(command -v date)"
rm -f "$tmp/stub/date"
printf '#!/bin/sh\ncase "$*" in\n  +%%F | +%%Y-%%m-%%d) cat "%s/today" ;;\n  *) exec "%s" "$@" ;;\nesac\n' \
  "$tmp" "$real_date" > "$tmp/stub/date"
chmod +x "$tmp/stub/date"
echo 2030-01-15 > "$tmp/today"

# What the script derives from its own location: a candidate, a manifest and
# the book. Three stub engines answer `uci` with the name the manifest gives
# them, which is all identify() asks. The candidate is written once the
# sandbox has a commit, below, because what it answers is that commit.
: > "$tmp/books/8moves_v3.pgn"

for name in alpha bravo charlie; do
  printf '#!/bin/sh\nprintf "id name %s\\nuciok\\n"\n' "$name" > "$tmp/engine_$name"
  chmod +x "$tmp/engine_$name"
  printf '%s\t%s\t%s\tsmoke\ttag\tmd5\n' "$name" "$tmp/engine_$name" "$name-ccrl" \
    >> "$tmp/references.tsv"
done

# The candidate's stamp is checked against HEAD and the tree's state (cases 8
# to 18), so the sandbox is a repository with two commits -- the first is the
# stale build's -- and a clean tree: `.gitignore` ignores everything the
# sandbox writes, so rating.sh's `git add -A` finds nothing beyond HEAD. A
# `.md` file is not ignored, so a case can leave an untracked note. `sub` is a
# nested repository committed as a gitlink, as tests/doctest is in the tree:
# a file changed inside it makes `git diff HEAD` dirty and leaves the
# `git add -A` tree clean (case 15).
git -C "$tmp" init -q
printf '*\n!*.md\n' > "$tmp/.gitignore"
echo one > "$tmp/tracked.txt"
commit_sandbox()
{
  git -C "$tmp" add -f .gitignore tracked.txt
  git -C "$tmp" -c user.email=smoke@example.invalid -c user.name=smoke \
    commit -q -m "$1"
}
commit_sandbox "smoke, the stale build's commit"
old_sha="$(git -C "$tmp" rev-parse --short HEAD)"
echo two > "$tmp/tracked.txt"
mkdir -p "$tmp/sub"
git -C "$tmp/sub" init -q
echo inside > "$tmp/sub/inside.txt"
git -C "$tmp/sub" add inside.txt
git -C "$tmp/sub" -c user.email=smoke@example.invalid -c user.name=smoke \
  commit -q -m "submodule"
git -C "$tmp" add -f sub 2> /dev/null
commit_sandbox "smoke"
head_sha="$(git -C "$tmp" rev-parse --short HEAD)"
head_full="$(git -C "$tmp" rev-parse HEAD)"

# A candidate that answers `id name` with the argument, as chesso's stamp does
# since S212: `Chesso <sha>[-dirty] <arch>`.
plant_candidate()
{
  printf '#!/bin/sh\nprintf "id name %s\\nuciok\\n"\n' "$1" > "$tmp/build/src/chesso"
  chmod +x "$tmp/build/src/chesso"
}
plant_candidate "Chesso $head_sha smoke"

# Runs the sandboxed script and prints its exit status; output lands in
# out.txt inside the sandbox. PATH is the stub directory and nothing else.
# `--bracket` unless an argument is given; an empty one is a rated run. The
# run directory is emptied first, so a file in it is this run's; then, when
# `sandbox_page` names a file, it is put there as the run's list page. The
# list's site and every proxy are the fake on 127.0.0.1.
run_sandbox()
{
  local mode_arg="${1-${sandbox_mode---bracket}}"
  rm -rf "$tmp/out/run"
  if [[ -n "${sandbox_page-}" ]]; then
    mkdir -p "$tmp/out/run"
    cp -p "$sandbox_page" "$tmp/out/run/ccrl_list.html"
  fi
  (
    cd "$tmp" || exit 127
    export CCRL_LIST_URL="$site_url/ccrl/404/rating_list_all.html"
    export http_proxy="$site_url" https_proxy="$site_url" HTTP_PROXY="$site_url" HTTPS_PROXY="$site_url"
    export no_proxy=127.0.0.1 NO_PROXY=127.0.0.1
    export PATH="$tmp/stub" OUT="$tmp/out/run" TMPDIR="$tmp/out"
    # Unquoted on purpose: an empty mode is no argument, a rated run.
    ./rating.sh $mode_arg
  ) > "$tmp/out.txt" 2>&1
  echo $?
}

show()
{
  echo "--- out.txt ---" >&2
  sed 's/^/    /' "$tmp/out.txt" >&2
  echo "--- end ---" >&2
}

markers() { grep -c 'RATING-RUN-' "$tmp/out.txt"; }
failed_markers() { grep -c 'RATING-RUN-FAILED' "$tmp/out.txt"; }

# 1. No way to count cores: one FAILED marker, naming cores.
status="$(run_sandbox)"
if [[ "$status" -eq 0 ]]; then
  fail "1: exited 0 with no way to count cores"; show
fi
if [[ "$(markers)" -ne 1 || "$(failed_markers)" -ne 1 ]]; then
  fail "1: expected exactly one RATING-RUN-FAILED line, got $(markers) marker(s)"; show
fi
if ! grep -q 'RATING-RUN-FAILED:.*core' "$tmp/out.txt"; then
  fail "1: the marker does not say what is missing (cores)"; show
fi
if grep -q 'command not found' "$tmp/out.txt"; then
  fail "1: a 'command not found' reached the output"; show
fi

# 2. A core count and no ordo: the one marker names ordo.
printf '#!/bin/sh\necho 8\n' > "$tmp/stub/nproc"
chmod +x "$tmp/stub/nproc"
# The stub writes its argument vector one argument per line, which is what
# case 6 reads: what the script's comment claims and what fastchess is handed
# are two different statements, and only the second decides how a game ends.
cat > "$tmp/stub/fastchess" << 'STUB'
#!/bin/sh
printf '%s\n' "$@" > "$(dirname "$0")/../fastchess_args"
exit 0
STUB
chmod +x "$tmp/stub/fastchess"
status="$(run_sandbox)"
if [[ "$status" -eq 0 ]]; then
  fail "2: exited 0 with no ordo"; show
fi
if [[ "$(markers)" -ne 1 ]]; then
  fail "2: expected exactly one marker, got $(markers)"; show
fi
if ! grep -q 'RATING-RUN-FAILED:.*ordo' "$tmp/out.txt"; then
  fail "2: the marker does not name ordo"; show
fi

# 3. ordo present, no timeout and no gtimeout: the one marker names timeout,
#    and no engine was asked anything (the marker comes before the manifest
#    walk, so no 'id name' complaint appears).
printf '#!/bin/sh\nexit 0\n' > "$tmp/stub/ordo"
chmod +x "$tmp/stub/ordo"
status="$(run_sandbox)"
if [[ "$status" -eq 0 ]]; then
  fail "3: exited 0 with no GNU timeout"; show
fi
if [[ "$(markers)" -ne 1 ]]; then
  fail "3: expected exactly one marker, got $(markers)"; show
fi
if ! grep -q 'RATING-RUN-FAILED:.*timeout' "$tmp/out.txt"; then
  fail "3: the marker does not name timeout"; show
fi
if grep -q 'id name' "$tmp/out.txt"; then
  fail "3: an engine was probed before the timeout check"; show
fi

# 4. gtimeout present: every check passes, the manifest is walked through the
#    stub engines, the stub fastchess writes no PGN, and whatever kills the
#    run after that still ends it on a terminal marker line.
printf '#!/bin/sh\nshift 3\nexec "$@"\n' > "$tmp/stub/gtimeout"
chmod +x "$tmp/stub/gtimeout"
status="$(run_sandbox)"
if [[ "$status" -eq 0 ]]; then
  fail "4: exited 0 with a fastchess that played nothing"; show
fi
if ! grep -qE 'RATING-RUN-(DONE|FAILED|INVALID)' "$tmp/out.txt"; then
  fail "4: no terminal marker after the checks passed"; show
fi
if ! grep -q 'opponents   alpha bravo charlie' "$tmp/out.txt"; then
  fail "4: the run did not get past the checks to the banner"; show
fi

# 6. The resignation the gauntlet plays under is two-sided, at the score and
#    movecount DEC-174 fixed. Read off the argument vector of the run case 4
#    just made: the comment above the setting is prose and this is the setting.
if [[ ! -r "$tmp/fastchess_args" ]]; then
  fail "6: fastchess was never invoked, so the adjudication cannot be read"; show
else
  for token in -resign movecount=3 score=400 twosided=true; do
    if ! grep -q -x -- "$token" "$tmp/fastchess_args"; then
      fail "6: the resign adjudication did not reach fastchess as '$token'"
    fi
  done
fi

# 7. The report is the console through tools/trim_console.py (DEC-235, S241).
#    A stub fastchess prints a threefold-repetition block, a fifty-move block
#    and an "Incomplete mating PV" block: the report keeps the third whole and
#    the count of the first two per rule and engine, and console.txt beside it
#    keeps everything. The run still dies after fastchess -- no PGN -- on a
#    marker, as case 4 established; what is read here is what the pipeline
#    wrote before that.
cat > "$tmp/stub/fastchess" << 'STUB'
#!/bin/sh
printf '%s\n' "$@" > "$(dirname "$0")/../fastchess_args"
echo "Started game 1 of 2 (chesso vs alpha)"
echo "Warning; PV continues after threefold repetition - move a8d8 from alpha"
echo "Info; info depth 13 score cp 85"
echo "Position; startpos"
echo "Moves; d2d4 g8f6 c2c4"
echo "Warning; PV continues after fifty-move rule - move d6b5 from alpha"
echo "Info; info depth 9 score cp 12"
echo "Position; startpos"
echo "Moves; e2e4 e7e5"
echo "Warning; Incomplete mating PV - from chesso"
echo "Info; info score mate 6"
echo "Position; fen 8/8/8/8/8/8/8/8 w - - 0 1"
echo "Moves; d2d4 e7e6"
echo "Finished game 1 (chesso vs alpha): 1-0 {White wins by adjudication}"
exit 0
STUB
chmod +x "$tmp/stub/fastchess"
status="$(run_sandbox)"
report="$tmp/out/run/report.txt"
console="$tmp/out/run/console.txt"
if [[ ! -r "$report" || ! -r "$console" ]]; then
  fail "7: no report.txt and console.txt in the run directory"; show
else
  # Anchored on the warning line: the summary the tool appends names the
  # phrase itself, in its heading.
  if grep -q '^Warning; PV continues after' "$report"; then
    fail "7: a 'PV continues after' block reached the report"; show
  fi
  if ! grep -q '^Warning; Incomplete mating PV - from chesso$' "$report" \
     || ! grep -q '^Moves; d2d4 e7e6$' "$report"; then
    fail "7: the 'Incomplete mating PV' block did not reach the report whole"; show
  fi
  if ! grep -qE '^  threefold repetition +alpha +1$' "$report" \
     || ! grep -qE '^  fifty-move rule +alpha +1$' "$report" \
     || ! grep -q '^  total: 2 blocks, 8 lines$' "$report"; then
    fail "7: the report does not count the dropped blocks per rule and engine"; show
  fi
  if ! grep -q '^Finished game 1 ' "$report"; then
    fail "7: a game line did not reach the report"; show
  fi
  if [[ "$(grep -c '^Warning; PV continues after' "$console")" -ne 2 ]] \
     || ! grep -q '^Moves; d2d4 g8f6 c2c4$' "$console"; then
    fail "7: console.txt is not the unfiltered console"; show
  fi
  if ! grep -q '^console     console.txt beside this report' "$report"; then
    fail "7: the banner does not say where the unfiltered console is"; show
  fi
fi

# 8. The candidate line is what the binary answered, and the name fastchess
#    writes into the PGN carries its stamp. Read off case 7's run, whose
#    candidate answers HEAD's sha on a clean tree, so the banner has no
#    `uncommitted` line, no `diff` line and the run no candidate.diff. Until
#    S349 the line was git's `rev-parse` and the name the literal `chesso`
#    (2026-12-01_adversarial-F02).
if ! grep -q -x "candidate   Chesso $head_sha smoke" "$tmp/out.txt" \
   || ! grep -q -x "candidate   Chesso $head_sha smoke" "$report"; then
  fail "8: the banner's candidate line is not the binary's 'id name'"; show
fi
if ! grep -q -x "pgn name    chesso-$head_sha" "$tmp/out.txt"; then
  fail "8: the banner does not name the candidate as the PGN will"; show
fi
if grep -q -E '^(uncommitted|diff) ' "$tmp/out.txt" \
   || [[ -e "$tmp/out/run/candidate.diff" ]]; then
  fail "8: a clean tree and a clean build printed an uncommitted or diff line, or saved a diff"; show
fi
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x -- "name=chesso-$head_sha" "$tmp/fastchess_args"; then
  fail "8: fastchess was not handed the candidate as 'name=chesso-$head_sha'"; show
fi

# A refusal: non-zero, one marker, which is a FAILED one carrying every
# pattern given, and fastchess never invoked -- the refusal is before the
# first game, not after a run that happened to die.
expect_refused()
{
  local label="$1" pattern
  shift
  rm -f "$tmp/fastchess_args"
  status="$(run_sandbox)"
  if [[ "$status" -eq 0 ]]; then
    fail "$label: exited 0"; show
  fi
  if [[ "$(markers)" -ne 1 || "$(failed_markers)" -ne 1 ]]; then
    fail "$label: expected exactly one RATING-RUN-FAILED line, got $(markers) marker(s)"; show
  fi
  for pattern in "$@"; do
    if ! grep -q "RATING-RUN-FAILED:.*$pattern" "$tmp/out.txt"; then
      fail "$label: the marker does not name '$pattern'"; show
    fi
  done
  if [[ -e "$tmp/fastchess_args" ]]; then
    fail "$label: fastchess was invoked, so the refusal came after the games started"; show
  fi
}

# 9. A build left from the earlier commit: the stamp is not HEAD's.
plant_candidate "Chesso $old_sha smoke"
expect_refused "9 (stale build)" "'$old_sha'.*'$head_sha'"

# 10. A `-dirty` build on a clean tree: built from a state that no longer
#     exists on disk.
plant_candidate "Chesso $head_sha-dirty smoke"
expect_refused "10 (dirty build, clean tree)" "'$head_sha-dirty'" "$head_sha"

# 11. A tree whose only edit is staged is dirty, so the same `-dirty` build
#     plays; the banner counts what is uncommitted, and the diff it played
#     is saved beside the report with its blob id on the banner (DEC-254's
#     candidate.diff). The precondition first: `git diff --quiet`, the
#     banner's test until S349, reads this tree as clean, so the case tells
#     the two tests apart. Until S349's fast check the candidate line ended
#     `+ uncommitted changes` here, which read as if the edits were rated.
echo three > "$tmp/tracked.txt"
git -C "$tmp" add tracked.txt
if ! git -C "$tmp" diff --quiet; then
  fail "11: precondition: 'git diff --quiet' should read a fully staged tree as clean"
fi
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if ! grep -q -x "candidate   Chesso $head_sha-dirty smoke" "$tmp/out.txt"; then
  fail "11: the candidate line is not the -dirty build's answer"; show
fi
if ! grep -q -x "uncommitted at launch: 1 tracked file(s) differ from HEAD, 0 untracked" "$tmp/out.txt"; then
  fail "11: the banner does not count the staged edit as uncommitted"; show
fi
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x -- "name=chesso-$head_sha-dirty" "$tmp/fastchess_args"; then
  fail "11: a -dirty build on a dirty tree did not reach fastchess as 'name=chesso-$head_sha-dirty'"; show
fi
diff_file="$tmp/out/run/candidate.diff"
if [[ ! -s "$diff_file" ]] || ! grep -q -x '+three' "$diff_file"; then
  fail "11: no candidate.diff holding the staged edit beside the report"; show
else
  blob="$(git -C "$tmp" hash-object --no-filters "$diff_file")"
  if ! grep -q "^diff        candidate.diff beside this report, blob $blob: " "$tmp/out.txt"; then
    fail "11: the banner does not carry candidate.diff's blob id $blob"; show
  fi
fi
git -C "$tmp" checkout -q HEAD -- tracked.txt

# 12. Not this engine, a bare `Chesso` with no stamp, and no answer at all.
plant_candidate "Stockfish 17"
expect_refused "12 (another engine)" "Stockfish 17" "not this engine"
plant_candidate "Chesso"
expect_refused "12 (no stamp)" "no build stamp" "$head_sha"
printf '#!/bin/sh\nexit 0\n' > "$tmp/build/src/chesso"
expect_refused "12 (no id name)" "no 'id name'"
plant_candidate "Chesso $head_sha smoke"

# Cases 13 to 15 hold `-dirty` to the stamp's own test, `git diff --quiet
# HEAD` (cmake/build_info.cmake), in both directions. S349's first version
# keyed it on the `git add -A` tree, and the two disagree on untracked files
# and on submodules; its fast check found all three holes below.

# 13. An untracked note makes the `git add -A` tree dirty and leaves the
#     tracked files clean: a `-dirty` build is still refused, and a clean one
#     plays with the note counted on the banner and no diff saved.
echo note > "$tmp/note.md"
if [[ "$(git -C "$tmp" ls-files --others --exclude-standard)" != "note.md" ]] \
   || ! git -C "$tmp" diff --quiet HEAD; then
  fail "13: precondition: the note should be the one untracked file and the tracked files clean"
fi
plant_candidate "Chesso $head_sha-dirty smoke"
expect_refused "13 (untracked note, -dirty build)" "'$head_sha-dirty'" "git diff HEAD"
plant_candidate "Chesso $head_sha smoke"
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x -- "name=chesso-$head_sha" "$tmp/fastchess_args"; then
  fail "13: a clean build beside an untracked note did not play as 'name=chesso-$head_sha'"; show
fi
if ! grep -q -x "uncommitted at launch: 0 tracked file(s) differ from HEAD, 1 untracked" "$tmp/out.txt" \
   || [[ -e "$tmp/out/run/candidate.diff" ]]; then
  fail "13: the untracked note is not counted on the banner, or a diff was saved for a clean build"; show
fi
rm -f "$tmp/note.md"

# 14. A tracked edit the build does not have: a clean stamp on a tree
#     `git diff HEAD` reads dirty is refused, the remedy a rebuild.
echo four > "$tmp/tracked.txt"
expect_refused "14 (tracked edit, clean build)" "'$head_sha'" "built without" "cmake --build build"
git -C "$tmp" checkout -q HEAD -- tracked.txt

# 15. A file changed inside the submodule: `git diff HEAD` reads dirty and
#     the `git add -A` tree is HEAD's. A `-dirty` build plays, its diff empty
#     and the banner saying why; a clean build is refused, as in 14.
echo changed >> "$tmp/sub/inside.txt"
if [[ "$(git -C "$tmp" diff --name-only HEAD)" != "sub" ]] \
   || [[ -n "$(git -C "$tmp" ls-files --others --exclude-standard)" ]]; then
  fail "15: precondition: 'git diff HEAD' should name the submodule alone, and nothing be untracked"
fi
plant_candidate "Chesso $head_sha-dirty smoke"
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x -- "name=chesso-$head_sha-dirty" "$tmp/fastchess_args"; then
  fail "15: a -dirty build beside a changed submodule did not play"; show
fi
if [[ ! -e "$tmp/out/run/candidate.diff" || -s "$tmp/out/run/candidate.diff" ]] \
   || ! grep -q "^diff        candidate.diff beside this report is empty: .*inside a submodule" "$tmp/out.txt"; then
  fail "15: the submodule-only diff is not saved empty with the banner saying why"; show
fi
plant_candidate "Chesso $head_sha smoke"
expect_refused "15 (changed submodule, clean build)" "'$head_sha'" "built without"
git -C "$tmp/sub" checkout -q -- inside.txt

# 16. The tune build (` tune` closing its `id name`) is a different program
#     under CHESSO_TUNE=ON (DEC-118): refused in a rated run, and played in a
#     bracket run under a name that says so.
plant_candidate "Chesso $head_sha smoke tune"
sandbox_mode=""
expect_refused "16 (tune build, rated)" "tune" "DEC-118"
unset sandbox_mode
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x -- "name=chesso-$head_sha-tune" "$tmp/fastchess_args"; then
  fail "16: a tune build in a bracket run did not play as 'name=chesso-$head_sha-tune'"; show
fi
plant_candidate "Chesso $head_sha smoke"

# 17. A stamp names a commit only at 7 characters or more: one character and
#     six of HEAD's own are refused, HEAD's full sha plays.
plant_candidate "Chesso ${head_sha:0:1} smoke"
expect_refused "17 (1-character stamp)" "under 7 characters"
plant_candidate "Chesso ${head_sha:0:6} smoke"
expect_refused "17 (6-character stamp)" "under 7 characters"
plant_candidate "Chesso $head_full smoke"
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x -- "name=chesso-$head_full" "$tmp/fastchess_args"; then
  fail "17: a stamp of HEAD's full sha did not play"; show
fi
plant_candidate "Chesso $head_sha smoke"

# 18. A candidate that never answers. The `gtimeout` stub above strips the
#     limit, so a silent engine would hang this test; this one records the
#     limit rating.sh asks for and enforces it in one second rather than
#     five, killing the probe after two at the latest, so the case costs about
#     a second and cannot hang. The probe ends empty and the candidate is
#     refused as one that did not answer.
cat > "$tmp/stub/gtimeout" << 'STUB'
#!/bin/sh
printf '%s %s %s\n' "$1" "$2" "$3" >> "$(dirname "$0")/../timeout_args"
shift 3
exec 3<&0
"$@" <&3 3<&- &
pid=$!
( sleep 1; kill -TERM "$pid" 2> /dev/null; sleep 1; kill -KILL "$pid" 2> /dev/null ) > /dev/null 2>&1 &
watch=$!
wait "$pid"
status=$?
kill "$watch" 2> /dev/null
exit "$status"
STUB
chmod +x "$tmp/stub/gtimeout"
printf '#!/bin/sh\nexec sleep 30\n' > "$tmp/build/src/chesso"
rm -f "$tmp/timeout_args"
expect_refused "18 (candidate never answers)" "no 'id name' line within 5s"
if [[ "$(grep -c -x -- '-k 1 5' "$tmp/timeout_args" 2> /dev/null)" -ne 4 ]] \
   || [[ "$(grep -c '' "$tmp/timeout_args" 2> /dev/null)" -ne 4 ]]; then
  fail "18: expected four probes, three opponents and the candidate, each under '-k 1 5'"
  sed 's/^/    /' "$tmp/timeout_args" >&2 2> /dev/null
fi
printf '#!/bin/sh\nshift 3\nexec "$@"\n' > "$tmp/stub/gtimeout"
plant_candidate "Chesso $head_sha smoke"

# Cases 19 and 20 each add one opponent to the sandbox's manifest, and the
# three-row manifest is put back after each.
cp "$tmp/references.tsv" "$tmp/references_three.tsv"
add_opponent()
{
  printf '%s\t%s\t%s\tsmoke\ttag\tmd5\n' "$1" "$tmp/engine_$1" "$1-ccrl" >> "$tmp/references.tsv"
}

# 19. An opponent that acts on a `quit` already in its input before it
#     answers `uci`, as Asymptote 0.8 and Daydreamer 2.0.0-pre2 did at S152's
#     install on 2026-12-02: a line waiting within a second of `uci` is read
#     first, and if it is `quit` the stub exits unanswered; with nothing
#     waiting it answers in full and then reads until `quit` or the end of its
#     input, so no probe can hang the case. Until S370 identify() sent `uci`
#     and `quit` in one write, which this stub answers with nothing, so the
#     run is refused before a game: "printed no 'id name' line within 5s of
#     'uci'". The wait is `read -t 1`, a whole second because the bash 3.2
#     macOS ships takes no fraction, and the case costs about that second.
#     The precondition first: the stub is the habit it names, silent to `uci`
#     and `quit` in one write.
cat > "$tmp/engine_delta" << 'STUB'
#!/bin/bash
IFS= read -r line
if IFS= read -r -t 1 line && [ "$line" = quit ]; then
  exit 0
fi
printf 'id name delta\nuciok\n'
while IFS= read -r line; do
  [ "$line" = quit ] && exit 0
done
STUB
chmod +x "$tmp/engine_delta"
if [[ -n "$(printf 'uci\nquit\n' | "$tmp/engine_delta")" ]]; then
  fail "19: precondition: the stub should print nothing to 'uci' and 'quit' sent in one write"
fi
add_opponent delta
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if grep -q 'RATING-RUN-FAILED:.*id name' "$tmp/out.txt" \
   || ! grep -q -x 'opponents   alpha bravo charlie delta' "$tmp/out.txt"; then
  fail "19: an engine that exits on a 'quit' already in its input was not identified"; show
fi
if [[ ! -r "$tmp/fastchess_args" ]] || ! grep -q -x -- 'name=delta' "$tmp/fastchess_args"; then
  fail "19: the engine identified late did not reach fastchess as 'name=delta'"; show
fi
if ls -d "$tmp/out"/chesso-identify.* > /dev/null 2>&1; then
  fail "19: identify() left a scratch directory in TMPDIR"
fi
cp "$tmp/references_three.tsv" "$tmp/references.tsv"

# 20. An opponent that answers at once and never exits on `quit`, Blunder
#     8.5.5's habit: its probe is ended by the limit identify() asks for, and
#     the name it printed first still identifies it. The gtimeout stub is
#     case 18's, enforcing the limit in one second rather than five, and it
#     records each probe's limit, engine and exit status, so the case reads
#     that every probe asked `-k 1 5` and that this one was ended by the
#     limit -- 143, TERM -- and did not exit on `quit`.
cat > "$tmp/engine_echo" << 'STUB'
#!/bin/sh
printf 'id name echo\nuciok\n'
exec sleep 30
STUB
chmod +x "$tmp/engine_echo"
cat > "$tmp/stub/gtimeout" << 'STUB'
#!/bin/sh
limit="$1 $2 $3"
shift 3
exec 3<&0
"$@" <&3 3<&- &
pid=$!
( sleep 1; kill -TERM "$pid" 2> /dev/null; sleep 1; kill -KILL "$pid" 2> /dev/null ) > /dev/null 2>&1 &
watch=$!
wait "$pid"
status=$?
kill "$watch" 2> /dev/null
printf '%s %s %s\n' "$limit" "$(basename "$1")" "$status" >> "$(dirname "$0")/../timeout_args"
exit "$status"
STUB
chmod +x "$tmp/stub/gtimeout"
add_opponent echo
rm -f "$tmp/fastchess_args" "$tmp/timeout_args"
status="$(run_sandbox)"
if grep -q 'RATING-RUN-FAILED:.*id name' "$tmp/out.txt" \
   || ! grep -q -x 'opponents   alpha bravo charlie echo' "$tmp/out.txt"; then
  fail "20: an engine that never exits on 'quit' was not identified"; show
fi
if ! grep -q -x -- '-k 1 5 engine_echo 143' "$tmp/timeout_args" 2> /dev/null \
   || [[ "$(grep -c -- '^-k 1 5 ' "$tmp/timeout_args" 2> /dev/null)" -ne 5 ]] \
   || [[ "$(grep -c '' "$tmp/timeout_args" 2> /dev/null)" -ne 5 ]]; then
  fail "20: expected five probes, four opponents and the candidate, each under '-k 1 5', and the stub's ended by the limit (143)"
  sed 's/^/    /' "$tmp/timeout_args" >&2 2> /dev/null
fi
printf '#!/bin/sh\nshift 3\nexec "$@"\n' > "$tmp/stub/gtimeout"
cp "$tmp/references_three.tsv" "$tmp/references.tsv"

# 21. The fastchess command line against a reference rating.sh given as the
#     third argument, in both modes: S370's accept (3), the diff DEC-143's
#     A/A question is read from when a change means to leave play alone. The
#     suite passes two arguments and skips it, because what to compare with
#     is a property of the change being made. Both scripts run in this
#     sandbox as it stands here -- three opponents, a clean tree, the
#     candidate at HEAD -- and the one argument in which two runs of the same
#     script differ, the snapshot's mktemp name, is masked before the diff.
if [[ -n "$reference_script" ]]; then
  for mode_arg in --bracket ""; do
    label="${mode_arg:-rated}"
    label="${label#--}"
    for side in reference tested; do
      if [[ "$side" == reference ]]; then
        cp "$reference_script" "$tmp/rating.sh"
      else
        cp "$rating_script" "$tmp/rating.sh"
      fi
      chmod +x "$tmp/rating.sh"
      rm -f "$tmp/fastchess_args"
      status="$(run_sandbox "$mode_arg")"
      if [[ ! -r "$tmp/fastchess_args" ]]; then
        fail "21 ($label): the $side script never invoked fastchess"; show
        : > "$tmp/fastchess_args"
      fi
      sed 's|/chesso-rated\.[A-Za-z0-9]*$|/chesso-rated.XXXXXX|' "$tmp/fastchess_args" > "$tmp/argv_$side"
    done
    if diff "$tmp/argv_reference" "$tmp/argv_tested" >&2; then
      echo "21 ($label): fastchess argv identical to the reference's," \
        "$(grep -c '' "$tmp/argv_tested") arguments, cksum $(cksum < "$tmp/argv_tested")"
    else
      fail "21 ($label): the fastchess command line differs from the reference's, diff above"
    fi
  done
  cp "$rating_script" "$tmp/rating.sh"
  chmod +x "$tmp/rating.sh"
fi

# 24. The candidate's build/ is a plain Release build, or the run is refused
#     before a game, the setting named (S361). rating.sh read nothing of
#     build/'s cache, so a Debug or `-pg` build was rated as the commit its
#     stamp names (2026-12-01_tools_methods-F02). Every case above runs with no
#     cache in build/, which reads `unrecorded` and refuses nothing.
plant_candidate "Chesso $head_sha smoke"
if [[ -n "$(git -C "$tmp" status --porcelain)" ]] || [[ -e "$tmp/build/CMakeCache.txt" ]]; then
  fail "24 precondition: the tree is not clean, or build/ already holds a cache"; show
fi
for entry in "CMAKE_BUILD_TYPE:STRING=Debug|CMAKE_BUILD_TYPE 'Debug'" \
  "CMAKE_BUILD_TYPE:STRING=RelWithDebInfo|CMAKE_BUILD_TYPE 'RelWithDebInfo'" \
  "CMAKE_BUILD_TYPE:STRING=|CMAKE_BUILD_TYPE ''" \
  "CMAKE_CXX_FLAGS:STRING=-pg|CMAKE_CXX_FLAGS '-pg'" \
  "SANITIZER:BOOL=ON|SANITIZER 'ON'" \
  "CHESSO_PGO:STRING=use|CHESSO_PGO 'use'"; do
  printf '%s\n' "${entry%%|*}" > "$tmp/build/CMakeCache.txt"
  expect_refused "24 (${entry%%|*})" "build/ is configured ${entry#*|}"
done
printf 'CMAKE_BUILD_TYPE:STRING=Release\nCMAKE_CXX_COMPILER:FILEPATH=/usr/bin/g++-13\nCMAKE_CXX_FLAGS:STRING=\nSANITIZER:BOOL=OFF\nCHESSO_PGO:STRING=off\n' \
  > "$tmp/build/CMakeCache.txt"
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x 'build       type Release  cxx /usr/bin/g++-13' "$tmp/out.txt"; then
  fail "24 (control): a plain Release build/ did not play with its build type and compiler on the banner"; show
fi
rm -f "$tmp/build/CMakeCache.txt" "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" ]] \
   || ! grep -q -x 'build       type unrecorded  cxx unrecorded' "$tmp/out.txt"; then
  fail "24 (no cache): build/ with no cache did not play with 'unrecorded' on the banner"; show
fi

# 25. A candidate older than a file under src/, cmake/ or CMakeLists.txt is
#     refused before a game, with the command that clears it under Ninja
#     (S361): built, then edited, its stamp and `git diff HEAD` agree, as an
#     ignored or untracked source leaves them. Times set outright, in order.
plant_candidate "Chesso $head_sha smoke"
mkdir -p "$tmp/src"
echo "int edited = 1;" > "$tmp/src/edited.cpp"
touch -t 202201010000 "$tmp/build/src/chesso"
touch -t 202301010000 "$tmp/src/edited.cpp"
if [[ ! "$tmp/src/edited.cpp" -nt "$tmp/build/src/chesso" ]]; then
  fail "25 precondition: the source is not newer than the binary"
fi
expect_refused "25 (a source newer than the binary)" \
  "src/edited.cpp is newer than .*; rebuild it with 'cmake --build build --clean-first' and run again"
touch -t 202401010000 "$tmp/build/src/chesso"
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" ]]; then
  fail "25 (control): a binary newer than every source did not play"; show
fi
rm -rf "$tmp/src"

# Cases 26 to 32 (S355): the list's request names nobody, and a rated run reads
# the list before its first game. Until S355 the tool sent `User-Agent:
# chesso-S087`, and rating.sh first asked for the list after the games, so a
# site that did not answer cost a finished run.
day_cache="$tmp/.tuning/ccrl/ccrl_list_$(cat "$tmp/today").html"
run_page="$tmp/out/run/ccrl_list.html"
fresh_site()
{
  echo "$1" > "$tmp/site/mode"
  : > "$tmp/site/requests.log"
}

# 26. The tool's request, caught by a stub in place of urlopen: one request,
#     its client string generic, and nothing in its URL, headers or body that
#     names the project.
tool="$(dirname "$rating_script")/tools/ccrl_rating.py"
fresh_site page
(
  export http_proxy="$site_url" https_proxy="$site_url" HTTP_PROXY="$site_url" HTTPS_PROXY="$site_url"
  unset CCRL_LIST_URL
  python3 -I - "$tool" "$tmp/request_26" "$tmp/site/page.html" "$tmp/cache_26.html" << 'PY'
import importlib.util, sys, urllib.request
tool, out, page, cache = sys.argv[1:5]
spec = importlib.util.spec_from_file_location('ccrl_rating', tool)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
asked = []
class Answer:
    def read(self):
        with open(page, 'rb') as f:
            return f.read()
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
def urlopen(request, *args, **kwargs):
    asked.append(request)
    return Answer()
urllib.request.urlopen = urlopen
sys.argv = ['ccrl_rating.py', '--cache', cache, 'alpha-ccrl']
status = module.main()
with open(out, 'w') as f:
    for request in asked:
        f.write('url %s\n' % request.full_url)
        for key, value in request.header_items():
            f.write('header %s: %s\n' % (key, value))
        f.write('data %r\n' % (request.data,))
    f.write('asked %d status %d\n' % (len(asked), status))
PY
) > /dev/null 2>&1
if ! grep -q -x 'asked 1 status 0' "$tmp/request_26" 2> /dev/null || [[ "$(asked)" -ne 0 ]]; then
  fail "26: precondition: the stub should be asked once, the fake site never, and the tool exit 0"
  sed 's/^/    /' "$tmp/request_26" >&2 2> /dev/null
fi
if ! grep -q -x 'header User-agent: rating-list-reader/1.0' "$tmp/request_26" 2> /dev/null \
   || grep -q -i 'chesso' "$tmp/request_26" 2> /dev/null; then
  fail "26: the list's request does not carry 'User-agent: rating-list-reader/1.0', or names the project"
  sed 's/^/    /' "$tmp/request_26" >&2 2> /dev/null
fi

sandbox_mode=""

# 27. No copy of today's list, only yesterday's, and a site that answers 503:
#     refused before a game, the remedy in the words, after the fake site was
#     really asked once; nothing is left that a retry would take for today's.
mkdir -p "$tmp/.tuning/ccrl"
rm -f "$day_cache" "$day_cache.part"
cp "$tmp/site/page.html" "$tmp/.tuning/ccrl/ccrl_list_2030-01-14.html"
fresh_site down
expect_refused "27 (site down, no copy of today's)" \
  "could not be read before the first game" "nothing was played" "run again once the site answers"
if [[ "$(asked)" -ne 1 || "$(asked_outside)" -ne 0 ]]; then
  fail "27: the fake site was asked $(asked) time(s), $(asked_outside) for another host, where once for the list is the precondition"
fi
if [[ -e "$day_cache" || -e "$day_cache.part" ]]; then
  fail "27: a refused fetch left $day_cache or its .part behind"
fi

# 28. The site answers: the list is fetched once, as the run's first request,
#     read whole by the tool before a game, kept as today's copy and as the
#     run's own page, and its "Computed on" date is on the banner.
fresh_site page
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ "$(asked)" -ne 1 || "$(asked_outside)" -ne 0 ]] \
   || ! grep -q -x '  User-Agent: rating-list-reader/1.0' "$tmp/site/requests.log"; then
  fail "28: the fake site was asked $(asked) time(s), $(asked_outside) for another host, or not as 'rating-list-reader/1.0', where once is expected"
  sed 's/^/    /' "$tmp/site/requests.log" >&2
fi
if [[ ! -r "$tmp/fastchess_args" ]]; then
  fail "28: a run whose list was read did not play"; show
fi
if ! cmp -s "$tmp/site/page.html" "$day_cache" || ! cmp -s "$tmp/site/page.html" "$run_page"; then
  fail "28: the page is not kept as today's copy $day_cache and as the run's $run_page"; show
fi
if ! grep -q -x "list        ccrl_list.html beside this report, Computed on November 28, 2026, CCRL_LIST_URL=$site_url/ccrl/404/rating_list_all.html" "$tmp/out/run/report.txt" 2> /dev/null; then
  fail "28: the report's banner does not carry the list's 'Computed on' date and the CCRL_LIST_URL it was read from"; show
fi
if ! grep -q $'^alpha-ccrl\t2500\t' "$tmp/out/run/anchors.tsv" 2> /dev/null; then
  fail "28: anchors.tsv was not read from the list before the games"; show
fi

# 29. A second run the same day, the site down: today's copy is read and the
#     site never asked.
fresh_site down
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ "$(asked)" -ne 0 ]]; then
  fail "29: the site was asked $(asked) time(s) though today's copy is there"
fi
if [[ ! -r "$tmp/fastchess_args" ]] || ! cmp -s "$day_cache" "$run_page"; then
  fail "29: today's copy did not play as the run's page"; show
fi

# 30. A page that is not the list is not taken: one the site serves that
#     names no anchor -- a challenge page, say -- refused and not kept; and a
#     copy of today's without a "Computed on" line, refused and named, the
#     site never asked.
rm -f "$day_cache"
echo '<html><p>Just a moment...</p></html>' > "$tmp/site/not_the_list.html"
cp "$tmp/site/page.html" "$tmp/site/the_list.html"
cp "$tmp/site/not_the_list.html" "$tmp/site/page.html"
fresh_site page
expect_refused "30 (a page with no anchor)" "does not name every anchor" "nothing was played"
if [[ "$(asked)" -ne 1 || -e "$day_cache" || -e "$day_cache.part" ]]; then
  fail "30: the site was asked $(asked) time(s), where once, or the page was kept as today's"
fi
cp "$tmp/site/the_list.html" "$tmp/site/page.html"
list_page alpha-ccrl bravo-ccrl charlie-ccrl | grep -v 'Computed on' > "$day_cache"
fresh_site down
expect_refused "30 (no 'Computed on')" "no 'Computed on' line" "$day_cache" "nothing was played"
if [[ "$(asked)" -ne 0 ]]; then
  fail "30: the site was asked $(asked) time(s) though today's copy is there"
fi
rm -f "$day_cache"

# 31. A page already in the run directory, as S152's and S267's scripts hand
#     it over, is the run's list: no copy of today's, the site down, and the
#     run plays without asking it.
sandbox_page="$tmp/site/the_list.html"
fresh_site down
rm -f "$tmp/fastchess_args"
status="$(run_sandbox)"
if [[ ! -r "$tmp/fastchess_args" || "$(asked)" -ne 0 || -e "$day_cache" ]]; then
  fail "31: a run handed its page did not play on it alone: asked $(asked) time(s)"; show
fi
unset sandbox_page

# 32. Midnight: a run fetches before its first game, the day turns while it
#     plays, and the site stops answering. The end solves on the run's own
#     page and asks nothing: one request in all, and the run ends DONE. The
#     fastchess here writes one game and a log, moves the day on, and counts
#     what the site has been asked at that moment.
cp "$tmp/stub/fastchess" "$tmp/fastchess_before_32"
cat > "$tmp/stub/fastchess" << STUB
#!/bin/sh
prev=""
for arg in "\$@"; do
  [ "\$prev" = "-pgnout" ] && pgn="\${arg#file=}"
  [ "\$prev" = "-log" ] && log="\${arg#file=}"
  prev="\$arg"
done
printf '%s\n' "\$@" > "$tmp/fastchess_args"
printf '[Event "s355"]\n[White "chesso"]\n[Black "alpha"]\n[Result "1-0"]\n[Termination "normal"]\n\n1. e4 1-0\n' > "\$pgn"
echo "S355 log" > "\$log"
echo 2030-01-16 > "$tmp/today"
echo down > "$tmp/site/mode"
grep -c '^[A-Z]' "$tmp/site/requests.log" > "$tmp/asked_at_midnight"
exit 0
STUB
chmod +x "$tmp/stub/fastchess"
fresh_site page
rm -f "$tmp/fastchess_args" "$tmp/asked_at_midnight"
status="$(run_sandbox)"
if [[ "$(cat "$tmp/asked_at_midnight" 2> /dev/null)" != 1 ]]; then
  fail "32: precondition: the site should be asked once before the games, read $(cat "$tmp/asked_at_midnight" 2> /dev/null)"; show
fi
if [[ "$(asked)" -ne 1 || "$(asked)" != "$(cat "$tmp/asked_at_midnight" 2> /dev/null)" ]]; then
  fail "32: the site was asked $(asked) time(s) in all, $(asked_outside) for another host, $(cat "$tmp/asked_at_midnight" 2> /dev/null) of them before midnight: the end asked after it"
  sed 's/^/    /' "$tmp/site/requests.log" >&2
fi
if [[ "$status" -ne 0 ]] || ! grep -q '^RATING-RUN-DONE rated OK ' "$tmp/out.txt" \
   || ! grep -q '^anchored on alpha at 2500 (CCRL alpha-ccrl):' "$tmp/out/run/report.txt" 2> /dev/null; then
  fail "32: a run that crossed midnight did not end DONE, solved on the list read before its first game"; show
fi
cp "$tmp/fastchess_before_32" "$tmp/stub/fastchess"
echo 2030-01-15 > "$tmp/today"
unset sandbox_mode

# Cases 22 and 23 (S371). fastchess ends its engines when it finishes, stops
# on an exception or catches SIGINT, and on nothing else: on 2026-12-02 a
# probe's fastchess died of SIGPIPE and ten engines ran on into the next run.
# This fastchess starts a fake engine, a copy of `sleep` named s371-engine,
# with its stdout on a pipe of its own as fastchess gives it, writes a last
# line to its console and its log, and dies of the signal `die_by` names.
# With `deaf` in the sandbox it starts a second engine that ignores TERM, so
# the KILL after it is needed. Beside the run stand a bystander of the same
# name and a watcher of the marker, each in the run's own process group and
# neither its descendant; both must outlive the run.
cp "$(command -v sleep)" "$tmp/s371-engine"
cat > "$tmp/s371_fastchess" << 'STUB'
#!/bin/sh
here="$(dirname "$0")/.."
log=""
prev=""
for arg in "$@"; do
  [ "$prev" = "-log" ] && log="${arg#file=}"
  prev="$arg"
done
printf '%s\n' "$@" > "$here/fastchess_args"
# An engine's PID is recorded only once `ps` reads it running under the fake
# engine's name: a `sleep` that is a wrapper or a multicall binary never does,
# and the case then fails instead of passing on an engine it never saw.
named()
{
  n=0
  while [ "$n" -lt 20 ]; do
    case "$(ps -o comm= -p "$1" 2> /dev/null)" in
      *s371-engine) echo "$1" >> "$here/engine_pids"; return 0 ;;
    esac
    sleep 0.05
    n=$((n + 1))
  done
}
: > "$here/engine_pids"
"$here/s371-engine" 30 > /dev/null &
named "$!"
if [ -e "$here/deaf" ]; then
  sh -c 'trap "" TERM; exec "$0" 30' "$here/s371-engine" > /dev/null &
  named "$!"
fi
echo "S371 log, last line" >> "$log"
echo "S371 console, last line"
kill -s "$(cat "$here/die_by")" $$
sleep 5
exit 97
STUB
chmod +x "$tmp/s371_fastchess"

# The PIDs given that still run as the fake engine: not gone, not a zombie
# waiting to be reaped, and not a PID handed to another program since.
s371_alive()
{
  local pid st comm
  for pid in "$@"; do
    read -r st comm <<< "$(ps -o stat=,comm= -p "$pid" 2> /dev/null)"
    [[ -n "$st" && "$st" != Z* && "$comm" == *s371-engine ]] && echo "$pid"
  done
}

# Runs `$1` (a command that runs the script under test in the sandbox and
# writes out.txt) with fastchess dying of `$2`, then checks: the marker `$3`
# and the dying status `$4` in out.txt, no engine the run started left, the
# bystander and the watcher alive, the console's and the log's last lines
# whole in the files `$5` and `$6`. Labels its failures `$7`.
s371_case()
{
  local run="$1" signal="$2" marker="$3" died="$4" console_file="$5" log_file="$6" label="$7"
  local bystander watcher watched left want=1
  [[ -e "$tmp/deaf" ]] && want=2
  echo "$signal" > "$tmp/die_by"
  rm -f "$tmp/engine_pids"
  : > "$tmp/out.txt"
  "$tmp/s371-engine" 30 > /dev/null 2>&1 &
  bystander=$!
  (
    n=0
    until grep -q -- "$marker" "$tmp/out.txt"; do
      ((n < 300)) || exit 124
      sleep 0.1
      n=$((n + 1))
    done
  ) &
  watcher=$!
  "$run"
  watched=0
  wait "$watcher" || watched=$?
  if ! grep -q -- "$marker" "$tmp/out.txt" || ! grep -q -- "$died" "$tmp/out.txt"; then
    fail "$label: fastchess did not die of SIG$signal before the marker [$marker], or no marker"; show
  fi
  if [[ "$(grep -c '' "$tmp/engine_pids" 2> /dev/null)" != "$want" ]]; then
    fail "$label: $(grep -c '' "$tmp/engine_pids" 2> /dev/null) of $want engine(s) were seen running as s371-engine, so the case shows nothing"; show
  fi
  left="$(s371_alive $(cat "$tmp/engine_pids" 2> /dev/null))"
  if [[ -n "$left" ]]; then
    fail "$label: engine(s) $(echo $left) started by the run's fastchess still run after its marker"
    kill -KILL $left 2> /dev/null
  fi
  if [[ -z "$(s371_alive "$bystander")" ]]; then
    fail "$label: the bystander s371-engine $bystander, outside the run, did not survive it"
  fi
  kill -KILL "$bystander" 2> /dev/null
  wait "$bystander" 2> /dev/null
  if ((watched != 0)); then
    fail "$label: the watcher ended $watched, not 0 on the marker"
  fi
  if [[ "$(tail -1 "$console_file" 2> /dev/null)" != "S371 console, last line" ]]; then
    fail "$label: $console_file does not end on the console's last line"; show
  fi
  if [[ "$(tail -1 "$log_file" 2> /dev/null)" != "S371 log, last line" ]]; then
    fail "$label: $log_file does not end on the log's last line"; show
  fi
}

# 22. rating.sh: the fake fastchess dies of SIGPIPE, then of SIGTERM with a
#     deaf engine beside; the run fails on its marker and no engine is left.
#     The filter is not cut short: the report holds the console's last line
#     and ends on the summary trim_console.py writes at its end.
cp "$tmp/s371_fastchess" "$tmp/stub/fastchess"
rating_run() { run_sandbox > /dev/null; }
for signal in PIPE TERM; do
  rm -f "$tmp/deaf"
  [[ "$signal" == TERM ]] && : > "$tmp/deaf"
  died=141
  [[ "$signal" == TERM ]] && died=143
  s371_case rating_run "$signal" "RATING-RUN-FAILED" "exited $died" \
    "$tmp/out/run/console.txt" "$tmp/out/run/fastchess.log" "22 (SIG$signal)"
  if ! grep -q -x 'S371 console, last line' "$tmp/out/run/report.txt" 2> /dev/null \
     || [[ "$(tail -1 "$tmp/out/run/report.txt" 2> /dev/null)" != '  total: 0 blocks, 0 lines' ]]; then
    fail "22 (SIG$signal): the report does not hold the console's last line and end on the filter's summary"; show
  fi
done
rm -f "$tmp/deaf"

# 23. adocs/data/S152_reading.sh's probe stage, the same two runs. The stage
#     is run from its first line, "# THE PROBE: ...", to the end of the file,
#     after a prelude that sets what the stages before it set: the checks
#     before that line need the workstation's pins, the anchors and the day's
#     list. The sampler is a stub; forfeit_report.py is the tree's.
s152_script="$(dirname "$rating_script")/adocs/data/S152_reading.sh"
s152_stage="$(sed -n '/^# THE PROBE: the candidate against the two bridges/,$p' "$s152_script" 2> /dev/null)"
if [[ "$s152_stage" != *'fastchess "${engine_args[@]}"'* ]]; then
  fail "23: no probe stage starting '# THE PROBE: the candidate against the two bridges' in $s152_script"
else
  s152="$tmp/s152"
  mkdir -p "$s152/adocs/data" "$s152/tools" "$s152/books" "$s152/out"
  echo 'import sys' > "$s152/adocs/data/S152_probe.py"
  cp "$(dirname "$rating_script")/tools/forfeit_report.py" "$s152/tools/forfeit_report.py"
  chmod +x "$s152/tools/forfeit_report.py"
  : > "$s152/books/8moves_v3.pgn"
  for name in alpha bravo charlie; do
    printf '%s\t%s\n' "$name" "$tmp/engine_$name" >> "$s152/out/manifest.tsv"
  done
  {
    echo 'set -uo pipefail'
    grep -E '^(cores|probe_rounds|adjudication)=' "$s152_script"
    echo "repo='$s152' out='$s152/out' cand_uci=alpha cand_bin='$tmp/engine_alpha'"
    echo 'bridges=(bravo charlie) record="$out/preflight.txt"'
    echo 'note() { echo "$*" | tee -a "$record"; }'
    echo 'cd "$out" || exit 1'
    printf '%s\n' "$s152_stage"
  } > "$tmp/s152_stage.sh"
  ln -sf "$(command -v nohup)" "$tmp/stub/nohup"
  s152_run()
  {
    rm -f "$s152/out/console.txt" "$s152/out/fastchess.log"
    (
      export PATH="$tmp/stub"
      bash "$tmp/s152_stage.sh"
    ) > "$tmp/out.txt" 2>&1
  }
  for signal in PIPE TERM; do
    rm -f "$tmp/deaf"
    [[ "$signal" == TERM ]] && : > "$tmp/deaf"
    died=141
    [[ "$signal" == TERM ]] && died=143
    s371_case s152_run "$signal" "S152-PROBE-RUN-DONE INVALID" "fastchess exited $died" \
      "$s152/out/console.txt" "$s152/out/fastchess.log" "23 (SIG$signal)"
  done
  rm -f "$tmp/deaf" "$tmp/stub/nohup"
fi
# 5. Static: no bare nproc, and both scripts parse.
for script in "$rating_script" "$release_script"; do
  # Code only: the comments in both scripts name the old form on purpose.
  if grep -v '^[[:space:]]*#' "$script" | grep -q '\$(nproc)'; then
    fail "5: $(basename "$script") still uses a bare \$(nproc)"
  fi
  if ! bash -n "$script"; then
    fail "5: $(basename "$script") does not parse"
  fi
done

if [[ $failures -ne 0 ]]; then
  echo "$failures failure(s)" >&2
  exit 1
fi

echo "ok"
