#!/usr/bin/env bash
# S403, beside (11) and S420's question: does a fast test that commits in a
# sandbox sign its commits on the MacBook, whose global git configuration
# says `commit.gpgsign true`, and what does that cost?
#
#   /bin/bash adocs/data/S403_signing.sh <outdir> <part> ...
#
#   (a) ten empty commits in a scratch repository with the caller's
#       configuration, then ten with `-c commit.gpgsign=false`, each set timed,
#       and whether the first carries a `gpgsig` header
#   (b) each named part of tests/test_gate_script.sh (`fastchess`: the whole
#       of tests/test_fastchess_script.sh) run three ways, one after the
#       other: as the caller's configuration makes it; with GIT_TRACE to a
#       file, which logs every `gpg` git starts, so the count is the number of
#       commits the part signed; and with GIT_CONFIG_GLOBAL at a two-line file
#       (`init.defaultbranch master`, `commit.gpgsign false`), the caller's
#       global configuration less its signing (the sandboxes set their own
#       user). GIT_TRACE and GIT_CONFIG_GLOBAL are not among the variables the
#       test unsets (`git rev-parse --local-env-vars`), so each reaches the
#       sandbox's git.
#
# Nothing here changes the caller's configuration. The last line is
# S403-SIGNING-DONE or S403-SIGNING-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S403-SIGNING-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
shift
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
cd "$repo" || exit 1
unset $(git rev-parse --local-env-vars)
export TIMEFORMAT=%R

echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), tree $(git rev-parse --short=12 HEAD), $(git --version)"
echo "# global commit.gpgsign=[$(git config --global commit.gpgsign)], gpg.program=[$(git config --global gpg.program)], $("$(git config --global gpg.program || echo gpg)" --version 2>&1 | head -n 1)"

scr="$out/commits"
rm -rf "$scr"
git init -q "$scr"
git -C "$scr" config user.email s403@example.invalid
git -C "$scr" config user.name s403
signed="$( { time (for i in 1 2 3 4 5 6 7 8 9 10; do git -C "$scr" commit -q --allow-empty -m "s$i" || exit 1; done) ; } 2>&1 )"
echo "(a) ten commits, the caller's configuration: [$signed] s; the last carries gpgsig: $(git -C "$scr" cat-file commit HEAD | grep -c '^gpgsig')"
unsigned="$( { time (for i in 1 2 3 4 5 6 7 8 9 10; do git -C "$scr" -c commit.gpgsign=false commit -q --allow-empty -m "u$i" || exit 1; done) ; } 2>&1 )"
echo "(a) ten commits, -c commit.gpgsign=false: [$unsigned] s; the last carries gpgsig: $(git -C "$scr" cat-file commit HEAD | grep -c '^gpgsig')"

nosign="$out/gitconfig_nosign"
printf '[init]\n\tdefaultBranch = master\n[commit]\n\tgpgsign = false\n' > "$nosign"
for part in "$@"; do
  if [[ "$part" == fastchess ]]; then
    cmd=(/bin/bash tests/test_fastchess_script.sh "$repo/fastchess.sh")
  else
    cmd=(/bin/bash tests/test_gate_script.sh tools/gate.sh "$part")
  fi
  for how in plain trace nosign; do
    log="$out/${part}_$how.out"
    before="$(sysctl -n vm.loadavg)"
    case "$how" in
      plain)
        { time "${cmd[@]}" > "$log" 2>&1 ; } 2> "$log.time"
        ;;
      trace)
        rm -f "$out/${part}.trace"
        { time env GIT_TRACE="$out/${part}.trace" "${cmd[@]}" > "$log" 2>&1 ; } 2> "$log.time"
        ;;
      nosign)
        { time env GIT_CONFIG_GLOBAL="$nosign" "${cmd[@]}" > "$log" 2>&1 ; } 2> "$log.time"
        ;;
    esac
    status=$?
    line="(b) $part, $how: exit $status, $(tail -n 1 "$log.time") s, [$(tail -n 1 "$log")], load before $before"
    if [[ "$how" == trace ]]; then
      line="$line; gpg started $(grep -c 'run_command:.*gpg' "$out/${part}.trace") times, git commit $(grep -cE "trace: (built-in|exec): git commit" "$out/${part}.trace") times"
    fi
    echo "$line"
  done
done
marked=1
echo "S403-SIGNING-DONE"
