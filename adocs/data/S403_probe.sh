#!/usr/bin/env bash
# S403 (2a) to (2c): the three readings S400's fast check made from bash 3.2's
# source and could not run (its F5), each by a run of its own on the MacBook.
#
#   /bin/bash adocs/data/S403_probe.sh <outdir>
#
# Builds one sandbox under <outdir> in the gate test's seventh sandbox's form
# (tests/test_gate_script.sh): a scratch git repository, a PATH of the same
# linked utilities -- `bash` among them, so the gate's `#!/usr/bin/env bash`
# is the caller's bash, /bin/bash 3.2.57 on the Mac -- stubs for cmake, ctest
# and clang-format.sh that record their calls and exit 0, the two caches, this
# checkout's tools/gate.sh with its `probe_deadline=` line alone replaced, and
# a stub build/src/chesso. Then:
#
#   (2b)(i)   the probe's process groups, read by `ps` while a binary hangs
#   (2b)(iii) INT, TERM and HUP, each sent to the PID of a gate (started from a
#             `set -m` subshell, as case 64 starts it) whose binary hangs,
#             deadline 30 s: status, marker, seconds, the stub and its sleep
#             read by PID afterwards (a zombie counts as gone, gone7's rule)
#   (2b)(ii)  the deadline's kill, deadline 3 s, the same PIDs read
#   (2c)      `Killed` searched in that run's stdout and stderr, kept apart
#   (2a)      adocs/data/S403_pty.py over the same sandbox: an interactive
#             /bin/bash under a pty, the gate typed into it with `&`
#
# The sandbox's own commits are not signed (`commit.gpgsign false` in it):
# what it reads is the probe, not gpg. Nothing is written outside <outdir>.
# A line `[1]+ Interrupt: 2`, or `... Terminated: 15` / `Hangup: 1` naming
# this script, is the `set -m` launcher's own job notice for the gate it
# started: the gate died of that signal (the exit trap's re-raise), where a
# plain `exit 130` would read `Exit 130`. It is not the gate's output.
# Prints the readings; the last line is S403-PROBE-DONE or S403-PROBE-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S403-PROBE-FAILED: exited before reporting"; fi' EXIT

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
out="${1:?outdir}"
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
unset $(git rev-parse --local-env-vars)

sb="$out/sandbox"
rm -rf "$sb"
mkdir -p "$sb/stub" "$sb/repo/tools" "$sb/repo/src" "$sb/repo/build/src" "$sb/repo/docs"
if git -C "$sb/repo" rev-parse --absolute-git-dir > /dev/null 2>&1; then
  marked=1
  echo "S403-PROBE-FAILED: $sb/repo is inside a git checkout"
  exit 1
fi

ps_bin="$(command -v ps)"
sleep_bin="$(command -v sleep)"
calls="$sb/calls.log"
now() { python3 -I -c 'import time; print("%.2f" % time.time())'; }
since() { python3 -I -c 'import sys; print("%.2f" % (float(sys.argv[2]) - float(sys.argv[1])))' "$1" "$2"; }

echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), tree $(git -C "$repo" rev-parse --short=12 HEAD)"
echo "# bash under test: $(command -v bash), $(bash -c 'echo $BASH_VERSION')"
echo "# load $(sysctl -n vm.loadavg), $(pmset -g batt | sed -n 2p | tr -s '\t' ' ')"
echo "# sandbox $sb"

for util in bash sh dirname basename mkdir rm cat chmod grep sed cut head tail \
            printf git env tr wc python3; do
  path="$(command -v "$util")" || { marked=1; echo "S403-PROBE-FAILED: no $util"; exit 1; }
  ln -s "$path" "$sb/stub/$util"
done
cat > "$sb/stub/cmake" << STUB
#!/bin/sh
echo "cmake \$*" >> "$calls"
exit 0
STUB
cat > "$sb/stub/ctest" << STUB
#!/bin/sh
echo "ctest \$*" >> "$calls"
exit 0
STUB
cat > "$sb/repo/clang-format.sh" << STUB
#!/bin/sh
echo "clang-format.sh \$*" >> "$calls"
exit 0
STUB
chmod +x "$sb/stub/cmake" "$sb/stub/ctest" "$sb/repo/clang-format.sh"
for dir in build build-tune; do
  tune=OFF
  [[ "$dir" == build-tune ]] && tune=ON
  mkdir -p "$sb/repo/$dir"
  printf '# This is the CMakeCache file.\nCMAKE_BUILD_TYPE:STRING=Release\nCHESSO_TUNE:BOOL=%s\nCMAKE_HOME_DIRECTORY:INTERNAL=%s\n' \
    "$tune" "$sb/repo" > "$sb/repo/$dir/CMakeCache.txt"
done
cp "$repo/.gitignore" "$sb/repo/.gitignore"

deadline()
{
  sed "s/^probe_deadline=[0-9]*\$/probe_deadline=$1/" "$repo/tools/gate.sh" > "$sb/repo/tools/gate.sh"
  chmod +x "$sb/repo/tools/gate.sh"
  [[ "$(grep -c "^probe_deadline=$1\$" "$sb/repo/tools/gate.sh")" == 1 ]]
}
stub()
{
  mkdir -p "$(dirname "$1")"
  printf '#!/bin/sh\n%s\n' "$2" > "$1"
  chmod +x "$1"
}
bench_body="cat > /dev/null
echo 'bestmove e2e4'
echo '12345 nodes 999 nps'"
# hang7's form: the stub's PID, then its sleep's, in hang.pids; waits on a
# 20 s sleep it started.
hang_body="cat > /dev/null
echo \$\$ > '$sb/hang.pids'
'$sleep_bin' 20 &
echo \$! >> '$sb/hang.pids'
wait"
alive()
{
  # alive <pid>: prints the pid's ps state after up to 2 s of polling, or
  # "gone" when it is absent or a zombie
  local state tries
  for tries in 1 2 3 4 5 6 7 8 9 10; do
    state="$("$ps_bin" -o stat= -p "$1" 2> /dev/null | tr -d ' ' || true)"
    case "$state" in "" | Z*) echo gone; return ;; esac
    "$sleep_bin" 0.2
  done
  echo "alive($state)"
}
reap()
{
  # kills, by PID, whatever hang.pids names that is still alive
  local pid
  for pid in $(cat "$sb/hang.pids" 2> /dev/null); do kill -9 "$pid" 2> /dev/null || true; done
}

r() { git -C "$sb/repo" "$@"; }
deadline 60 || { marked=1; echo "S403-PROBE-FAILED: no deadline line"; exit 1; }
stub "$sb/repo/build/src/chesso" "$bench_body"
echo a > "$sb/repo/src/a.cpp"
echo notes > "$sb/repo/docs/notes.md"
r init -q
r config user.email s403@example.invalid
r config user.name s403
r config commit.gpgsign false
r add .gitignore src docs
r commit -q -m "root

Bench: 12345"
: > "$calls"
(cd "$sb/repo" && PATH="$sb/stub" ./tools/gate.sh) > "$out/root.out" 2>&1
status=$?
echo "== precondition: the clean root through the whole chain: exit $status, [$(tail -n 1 "$out/root.out")], calls $(wc -l < "$calls" | tr -d ' ')"
grep -q '^GATE-DONE 12345$' "$out/root.out" || { marked=1; echo "S403-PROBE-FAILED: the sandbox's root does not pass"; exit 1; }

# --- (2b)(i) and (iii): the groups, and the exit trap's kill by signal ------
deadline 30
stub "$sb/repo/build/src/chesso" "$hang_body"
for sig in INT TERM HUP; do
  rm -f "$sb/hang.pids" "$sb/gate.pid" "$sb/signal.at"
  : > "$calls"
  (
    set -m
    cd "$sb/repo" || exit 127
    PATH="$sb/stub" ./tools/gate.sh > "$out/2b_$sig.out" 2> "$out/2b_$sig.err" &
    gate=$!
    echo "$gate" > "$sb/gate.pid"
    tries=0
    while ((tries < 150)) && [[ "$(wc -l 2> /dev/null < "$sb/hang.pids" | tr -d ' ')" != 2 ]]; do
      "$sleep_bin" 0.1
      tries=$((tries + 1))
    done
    stub_pid="$(head -n 1 "$sb/hang.pids" 2> /dev/null)"
    sleep_pid="$(sed -n 2p "$sb/hang.pids" 2> /dev/null)"
    echo "-- (2b)(i) while the binary hangs, before SIG$sig: pid ppid pgid stat command"
    p="$stub_pid"
    for role in stub sh subshell gate; do
      row="$("$ps_bin" -o pid=,ppid=,pgid=,stat=,command= -p "$p" 2> /dev/null)"
      echo "   $role: $row"
      p="$(echo "$row" | awk '{print $2}')"
    done
    echo "   sleep: $("$ps_bin" -o pid=,ppid=,pgid=,stat=,command= -p "$sleep_pid" 2> /dev/null)"
    now > "$sb/signal.at"
    kill -"$sig" "$gate"
    wait "$gate"
  ) > "$out/2b_$sig.launcher" 2>&1
  status=$?
  ended="$(now)"
  cat "$out/2b_$sig.launcher"
  secs="$(since "$(cat "$sb/signal.at")" "$ended")"
  stub_state="$(alive "$(head -n 1 "$sb/hang.pids")")"
  sleep_state="$(alive "$(sed -n 2p "$sb/hang.pids")")"
  reap
  echo "-- (2b)(iii) SIG$sig to the gate's PID $(cat "$sb/gate.pid"): exit $status, $secs s after the signal; stub $(head -n 1 "$sb/hang.pids") $stub_state, sleep $(sed -n 2p "$sb/hang.pids") $sleep_state"
  echo "   gate stdout: [$(tr '\n' '|' < "$out/2b_$sig.out")]"
  echo "   gate stderr: [$(tr '\n' '|' < "$out/2b_$sig.err")]"
  echo "   calls: [$(tr '\n' '|' < "$calls")]"
done

# --- (2b)(ii) and (2c): the deadline's kill, and the notice ------------------
deadline 3
rm -f "$sb/hang.pids"
: > "$calls"
started="$(now)"
(cd "$sb/repo" && PATH="$sb/stub" ./tools/gate.sh) > "$out/2bc_deadline.out" 2> "$out/2bc_deadline.err"
status=$?
ended="$(now)"
stub_state="$(alive "$(head -n 1 "$sb/hang.pids")")"
sleep_state="$(alive "$(sed -n 2p "$sb/hang.pids")")"
reap
echo "-- (2b)(ii) deadline 3 s over the hanging binary: exit $status after $(since "$started" "$ended") s; stub $(head -n 1 "$sb/hang.pids") $stub_state, sleep $(sed -n 2p "$sb/hang.pids") $sleep_state"
echo "   gate stdout: [$(tr '\n' '|' < "$out/2bc_deadline.out")]"
echo "   gate stderr: [$(tr '\n' '|' < "$out/2bc_deadline.err")]"
echo "-- (2c) 'Killed' in the deadline run: stdout $(grep -c 'Killed' "$out/2bc_deadline.out") lines, stderr $(grep -c 'Killed' "$out/2bc_deadline.err") lines"

# The same from a `set -m` launcher, as (iii)'s runs start the gate.
rm -f "$sb/hang.pids"
started="$(now)"
(
  set -m
  cd "$sb/repo" || exit 127
  PATH="$sb/stub" ./tools/gate.sh > "$out/2bc_deadline_m.out" 2> "$out/2bc_deadline_m.err" &
  wait "$!"
)
status=$?
ended="$(now)"
stub_state="$(alive "$(head -n 1 "$sb/hang.pids")")"
sleep_state="$(alive "$(sed -n 2p "$sb/hang.pids")")"
reap
echo "-- (2b)(ii) the same, the gate a job of a set -m subshell: exit $status after $(since "$started" "$ended") s; stub $stub_state, sleep $sleep_state; 'Killed' on stdout $(grep -c 'Killed' "$out/2bc_deadline_m.out"), stderr $(grep -c 'Killed' "$out/2bc_deadline_m.err")"
echo "   gate stderr: [$(tr '\n' '|' < "$out/2bc_deadline_m.err")]"

# --- (2a): the terminal, under a pty ----------------------------------------
# Three probes for the first session: HEAD's bench, the cached parent's `uci`
# and its bench, each stub sleeping 1 s and writing its own ps line first.
deadline 60
echo 60 >> "$sb/repo/docs/notes.md"
r add docs/notes.md
r commit -q -m "P, a documentation change"
p_short="$(r rev-parse --short HEAD)"
p_full="$(r rev-parse HEAD)"
echo s >> "$sb/repo/src/a.cpp"
r add src/a.cpp
r commit -q -m "S, a src change that claims no functional change

No functional change"
tty_log="$sb/tty_stubs.log"
# The files the driver puts in place for each of its sessions: the gate with
# the production 60 s and with 3 s, HEAD's binary answering after 1 s and
# hanging, each writing its own ps line first.
mkdir -p "$sb/alt"
sed "s/^probe_deadline=[0-9]*\$/probe_deadline=60/" "$repo/tools/gate.sh" > "$sb/alt/gate_60.sh"
sed "s/^probe_deadline=[0-9]*\$/probe_deadline=3/" "$repo/tools/gate.sh" > "$sb/alt/gate_3.sh"
stub "$sb/alt/chesso_answers" "cat > /dev/null
echo \"HEAD bench   \$('$ps_bin' -o pid=,pgid=,tpgid= -p \$\$)\" >> '$tty_log'
'$sleep_bin' 1
echo 'bestmove e2e4'
echo '12345 nodes 999 nps'"
stub "$sb/alt/chesso_hangs" "cat > /dev/null
echo \"HEAD bench   \$('$ps_bin' -o pid=,pgid=,tpgid= -p \$\$)\" >> '$tty_log'
echo \$\$ > '$sb/hang.pids'
'$sleep_bin' 20 &
echo \$! >> '$sb/hang.pids'
wait"
stub "$sb/repo/.ref-builds/$p_short/build/src/chesso" "input=\"\$(cat)\"
case \"\$input\" in *uci*) echo \"parent uci   \$('$ps_bin' -o pid=,pgid=,tpgid= -p \$\$)\" >> '$tty_log'; '$sleep_bin' 1; echo 'id name Chesso $p_full native' ;; esac
case \"\$input\" in *bench*) echo \"parent bench \$('$ps_bin' -o pid=,pgid=,tpgid= -p \$\$)\" >> '$tty_log'; '$sleep_bin' 1; echo 'bestmove e2e4'; echo '12345 nodes 999 nps' ;; esac"
cp "$sb/alt/gate_60.sh" "$sb/repo/tools/gate.sh"
cp "$sb/alt/chesso_answers" "$sb/repo/build/src/chesso"
: > "$tty_log"
: > "$calls"
(cd "$sb/repo" && PATH="$sb/stub" ./tools/gate.sh --build-parent) > "$out/2a_pre.out" 2>&1
echo "== (2a) precondition, the three probes without a terminal: exit $?, [$(tail -n 1 "$out/2a_pre.out")], stubs [$(cut -c 1-12 "$tty_log" | tr '\n' '|')], calls [$(tr '\n' '|' < "$calls")]"
: > "$tty_log"
python3 -I -B "$here/S403_pty.py" "$sb" "$out" "$ps_bin"
pty_status=$?
echo "== (2a) driver exit $pty_status"
reap

# --- (7d), beside the nohup run of S403_readings.sh: what 3.2's `trap -p`
# prints in a shell started with INT and HUP ignored (a background command of
# a non-interactive shell, under nohup), the form cases 64 and 72 read, and
# what a python3 started there sees of the same two signals.
nohup /bin/bash -c 'echo "trap -p in \$( ): [$(trap -p INT HUP)]"; echo "trap -p at top level: [$(trap -p INT HUP > "$1"; cat "$1")]"; python3 -I -c "import signal; print(\"python3 there: INT\", signal.getsignal(signal.SIGINT), \"HUP\", signal.getsignal(signal.SIGHUP))"' _ "$out/trap_p.txt" > "$out/7d_trap_p.out" 2>&1 &
wait "$!"
echo "-- (7d) a shell started by 'nohup ... &' from this script:"
sed 's/^/   /' "$out/7d_trap_p.out"

echo "# leftovers:$("$ps_bin" -A -o pid=,command= | grep -F "$sb" | grep -v grep | tr '\n' '|')"
marked=1
echo "S403-PROBE-DONE"
