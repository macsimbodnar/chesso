#!/usr/bin/env python3
"""S403 (2a): does bash 3.2's probe hand the terminal to the gate's group?

    python3 -I -B adocs/data/S403_pty.py <sandbox> <outdir> <ps>

Run by adocs/data/S403_probe.sh, which builds <sandbox> and the files under
<sandbox>/alt that each session puts in place. Each session is an interactive
/bin/bash (no rc files) under a pty of its own -- the pty its controlling
terminal, as a terminal window's is -- sitting at its prompt, and one line
typed into it that starts the gate as a background job, stderr on the
terminal unless the session says otherwise. Read every 0.1 s from outside:
`ps -o pid=,pgid=,tpgid=,stat=` of the interactive shell, each change of the
terminal's foreground group (tpgid) logged with the processes in that group.
Each stub binary writes the same line of its own at its start, which is after
the previous probe's `wait`. Once the gate's marker is on the terminal, a
line is typed to the shell and the shell is read for its answer.

Sessions:
  1. three probes (HEAD's bench, the cached parent's uci and bench), the
     production 60 s deadline, stderr on the terminal
  2. HEAD's binary hangs, a 3 s deadline, stderr on the terminal: the
     deadline path, and `Killed` searched for on the terminal
  3. as 1, the gate's stderr in a file: not the step's reading; the contrast
     that says whether stderr is what the terminal is reached through
Python 3.9 forms only (the Mac's /usr/bin/python3).
"""
import os
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import time

SB, OUT, PS = sys.argv[1], sys.argv[2], sys.argv[3]
REPO = os.path.join(SB, "repo")
STUB = os.path.join(SB, "stub")
ALT = os.path.join(SB, "alt")
TTY_LOG = os.path.join(SB, "tty_stubs.log")
PIDS = os.path.join(SB, "hang.pids")


def run(args):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          universal_newlines=True).stdout


def ps_row(pid):
    return " ".join(run([PS, "-o", "pid=,pgid=,tpgid=,stat=", "-p", str(pid)]).split())


def group_rows(pgid):
    rows = []
    for line in run([PS, "-A", "-o", "pid=,ppid=,pgid=,tpgid=,stat=,command="]).splitlines():
        f = line.split(None, 5)
        if len(f) >= 5 and f[2] == str(pgid):
            rows.append(" ".join(f[:5]) + " " + (f[5][:70] if len(f) > 5 else ""))
    return rows


def state(pid):
    """'gone' for a PID absent or a zombie after up to 2 s, else its state."""
    st = ""
    for _ in range(10):
        st = run([PS, "-o", "stat=", "-p", str(pid)]).strip()
        if st == "" or st.startswith("Z"):
            return "gone"
        time.sleep(0.2)
    return "alive(%s)" % st


class Session:
    def __init__(self):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            env = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": os.environ.get("HOME", "/"),
                   "TERM": "dumb", "PS1": "S403$ ", "HISTFILE": "/dev/null", "LANG": "C"}
            os.execve("/bin/bash", ["/bin/bash", "--noprofile", "--norc", "-i"], env)
        self.buf = b""
        self.eof = False

    def pump(self, timeout):
        if self.eof:
            time.sleep(timeout)
            return
        ready, _, _ = select.select([self.fd], [], [], timeout)
        if ready:
            try:
                data = os.read(self.fd, 4096)
            except OSError:
                data = b""
            if data:
                self.buf += data
            else:
                self.eof = True

    def text(self):
        return self.buf.decode("utf-8", "replace").replace("\r", "")

    def wait_for(self, pattern, timeout, start=0):
        end = time.time() + timeout
        while time.time() < end:
            m = re.search(pattern, self.text()[start:])
            if m:
                return m
            self.pump(0.1)
        return re.search(pattern, self.text()[start:])

    def type(self, line):
        try:
            os.write(self.fd, (line + "\n").encode())
            return True
        except OSError as e:
            return "write failed: %s" % e

    def exited(self):
        try:
            pid, status = os.waitpid(self.pid, os.WNOHANG)
        except ChildProcessError:
            return "reaped"
        if pid == 0:
            return None
        if os.WIFEXITED(status):
            return "exited %d" % os.WEXITSTATUS(status)
        return "signalled %d" % os.WTERMSIG(status)

    def close(self):
        if self.exited() is None:
            self.type("exit")
            end = time.time() + 2
            while time.time() < end and self.exited() is None:
                self.pump(0.1)
        if self.exited() is None:
            os.kill(self.pid, signal.SIGKILL)
            time.sleep(0.2)
            self.exited()
        os.close(self.fd)


def place(src, dst):
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o755)


def session(number, title, gate, binary, command, ceiling):
    print("== (2a) session %d: %s" % (number, title))
    place(os.path.join(ALT, gate), os.path.join(REPO, "tools", "gate.sh"))
    place(os.path.join(ALT, binary), os.path.join(REPO, "build", "src", "chesso"))
    open(TTY_LOG, "w").close()
    if os.path.exists(PIDS):
        os.remove(PIDS)
    s = Session()
    if not s.wait_for(r"S403\$ ", 10):
        print("   no prompt; transcript: %r" % s.text())
        s.close()
        return 1
    print("   shell %d before: pid pgid tpgid stat = %s" % (s.pid, ps_row(s.pid)))
    mark = len(s.text())
    s.type("stty -a | tr ' ' '\\n' | grep -x -e tostop -e -tostop")
    s.wait_for(r"\n-?tostop\n", 5, mark)
    s.type("cd '%s'" % REPO)
    s.wait_for(r"S403\$ $", 5)
    mark = len(s.text())
    t0 = time.time()
    s.type(command)
    m = s.wait_for(r"\[1\] (\d+)", 5, mark)
    gate = int(m.group(1)) if m else None
    print("   typed: %s" % command)
    print("   gate %s: pid pgid tpgid stat = %s" % (gate, ps_row(gate) if gate else "?"))
    last = None
    marker = None
    while time.time() - t0 < ceiling:
        row = ps_row(s.pid)
        fields = row.split()
        tpgid = fields[2] if len(fields) >= 3 else "?"
        if tpgid != last:
            print("   t=%5.2f s  shell %s  gate %s  -- tpgid %s holds: %s"
                  % (time.time() - t0, row, ps_row(gate) if gate else "?", tpgid,
                     " | ".join(group_rows(tpgid)) or "no process"))
            last = tpgid
        marker = re.search(r"GATE-(DONE|FAILED)[^\n]*", s.text()[mark:])
        if marker:
            break
        s.pump(0.1)
    print("   t=%5.2f s  marker: %s" % (time.time() - t0, marker.group(0) if marker else "none within %d s" % ceiling))
    end = time.time() + 1.0
    while time.time() < end:
        s.pump(0.1)
    print("   1 s after the marker: shell %s, gate %s" % (ps_row(s.pid), ps_row(gate) if gate else "?"))
    with open(TTY_LOG) as fh:
        for line in fh:
            print("   stub at its start: %s (pid pgid tpgid)" % " ".join(line.split()))
    mark2 = len(s.text())
    wrote = s.type("echo S403-ALIVE; /bin/ps -o pid=,pgid=,tpgid= -p $$")
    answer = s.wait_for(r"S403-ALIVE\n\s*(\d+\s+\d+\s+\d+)", 5, mark2)
    print("   typed a line after the marker (%s): %s; shell %s, exited: %s"
          % (wrote, "answered [%s]" % " ".join(answer.group(1).split()) if answer else "no answer within 5 s",
             ps_row(s.pid) or "gone", s.exited()))
    if os.path.exists(PIDS):
        with open(PIDS) as fh:
            for pid in fh.read().split():
                st = state(pid)
                print("   hang.pids %s: %s" % (pid, st))
                if st != "gone":
                    try:
                        os.kill(int(pid), signal.SIGKILL)
                    except OSError:
                        pass
    text = s.text()
    print("   'Killed' on the terminal: %d lines" % len(re.findall(r"Killed", text)))
    s.close()
    with open(os.path.join(OUT, "2a_session%d.tty" % number), "w") as fh:
        fh.write(text)
    print("   transcript (%s):" % os.path.join(OUT, "2a_session%d.tty" % number))
    for line in text.splitlines():
        print("   | " + line)
    return 0


def main():
    stub_path = "PATH='%s'" % STUB
    session(1, "three probes, deadline 60 s, stderr on the terminal",
            "gate_60.sh", "chesso_answers",
            "%s ./tools/gate.sh --build-parent &" % stub_path, 30)
    session(2, "HEAD's binary hangs, deadline 3 s, stderr on the terminal",
            "gate_3.sh", "chesso_hangs",
            "%s ./tools/gate.sh &" % stub_path, 30)
    session(3, "three probes, deadline 60 s, the gate's stderr in a file (contrast)",
            "gate_60.sh", "chesso_answers",
            "%s ./tools/gate.sh --build-parent 2> '%s' &" % (stub_path, os.path.join(SB, "session3.err")), 30)
    with open(os.path.join(SB, "session3.err")) as fh:
        print("   session 3's stderr file: [%s]" % "|".join(fh.read().splitlines()))
    place(os.path.join(ALT, "gate_60.sh"), os.path.join(REPO, "tools", "gate.sh"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
