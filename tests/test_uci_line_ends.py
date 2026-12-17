#!/usr/bin/env python3
"""A UCI line ends at `\\n` or at `\\r` (S459).

    python3 -B tests/test_uci_line_ends.py ENGINE

UCI.txt, the copy of the protocol this repository ships: "all command strings
the engine receives will end with '\\n'", and "Note: '\\n' can be 0x0d or
0x0a0d or any combination depending on your OS". ENGINE is the chesso binary,
driven over a pipe as a GUI drives it, in four line ends: `\\n`, a lone `\\r`,
`\\r\\n` and `\\n\\r`.

Properties, each in every line end:

  session   `isready`; `position startpos moves e2e4` then `fen`; `go depth 1`.
            Each group is written whole, its last line end included, and its
            reply is awaited while the input is still open, as a GUI awaits
            it: nothing follows the line end until the reply has come. The
            replies, clock values aside, are the `\\n` form's
  quit      `isready`, awaited, then `quit`: the engine ends while its input
            is still open, with status 0 and the `\\n` form's replies
  eof       `isready` and `fen` written at once and the input closed, with a
            line end after `fen`: the replies are the `\\n` form's
  eof-bare  the same with no line end after `fen`: the replies are still the
            `\\n` form's with its line end

The `\\n` form is first required to answer as the session means: one
`readyok`, a FEN that is not the one `fen` prints on a fresh engine, one
`bestmove`, no `info string refused`. So the comparisons are against replies
that say the lines were read. The empty line between the two bytes of `\\r\\n`
or `\\n\\r` must add no command and no reply, and every comparison above would
show a reply it printed.

A reply, or the engine's end once its input is closed, is awaited WAIT
seconds. On the green path it comes in milliseconds and the wait decides
nothing. On the red path, an engine waiting for a byte that
never comes, the wait turns a hang into a reading: the input is then closed and
what the engine printed after that is shown. An engine that does not end once
its input is closed is killed and read the same way.

Each failure is printed as `FAIL <property>[<line end>]: <why>`. Stdlib only.
Registered in the fast suite.
"""

import os
import select
import subprocess
import sys
import time

WAIT = 30

ENDS = (("\\n", b"\n"), ("\\r", b"\r"), ("\\r\\n", b"\r\n"), ("\\n\\r", b"\n\r"))

# The session's groups: the lines written at once, and what ends the wait for
# their reply, read on the lines printed since the group was written.
SESSION = (
    ((b"isready",), lambda new: "readyok" in new),
    ((b"position startpos moves e2e4", b"fen"), lambda new: len(new) >= 1),
    ((b"go depth 1",), lambda new: any(line.startswith("bestmove ") for line in new)),
)

# A bad CHESSO_BOOK_SEED in the caller's environment would print a refusal at
# start, ahead of every reply.
ENV = {name: value for name, value in os.environ.items() if name != "CHESSO_BOOK_SEED"}

failures = []


def fail(check, end_name, why):
    failures.append(f"{check}[{end_name}]: {why}")


class Engine:
    def __init__(self, path):
        self.proc = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0, env=ENV)
        self.out = b""

    def lines(self):
        """The complete lines printed so far."""
        return self.out.decode("ascii", "replace").split("\n")[:-1]

    def send(self, data):
        try:
            self.proc.stdin.write(data)
            return True
        except BrokenPipeError:
            return False

    def read_until(self, done, deadline):
        """Reads until done(lines) holds, the output ends or the deadline passes. True if done(lines) holds."""
        while not done(self.lines()):
            left = deadline - time.monotonic()
            if left <= 0 or not select.select([self.proc.stdout], [], [], left)[0]:
                return False
            chunk = os.read(self.proc.stdout.fileno(), 65536)
            if not chunk:
                return done(self.lines())
            self.out += chunk
        return True

    def close(self):
        """Closes the input, reads the output to its end and returns the exit status, None if it did not end."""
        try:
            self.proc.stdin.close()
        except BrokenPipeError:
            pass
        self.read_until(lambda lines: False, time.monotonic() + WAIT)
        try:
            return self.proc.wait(timeout=WAIT)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
            return None
        finally:
            self.proc.stdout.close()


def without_clock(lines):
    """The lines with the value after each `time` and `nps` word taken out: those move with the clock."""
    kept = []
    for line in lines:
        words = line.split()
        kept.append(" ".join("<clock>" if i > 0 and words[i - 1] in ("time", "nps") else word
                             for i, word in enumerate(words)))
    return kept


def shown(lines):
    return " | ".join(lines) if lines else "nothing"


def session(engine_path, end_name, end):
    """The session's replies, or None after a failure it has recorded."""
    engine = Engine(engine_path)
    for group, done in SESSION:
        before = len(engine.lines())
        written = engine.send(b"".join(line + end for line in group))
        if not written or not engine.read_until(lambda lines: done(lines[before:]), time.monotonic() + WAIT):
            command = " then ".join(line.decode() for line in group)
            engine.close()
            fail("session", end_name, f"`{command}` not answered while the input was open; "
                 f"once it was closed the engine printed {shown(engine.lines()[before:])}")
            return None
    status = engine.close()
    if status != 0:
        fail("session", end_name, f"exit status {status} after its input closed")
    return without_clock(engine.lines())


def quit_case(engine_path, end_name, end):
    """The replies before `quit` ended the engine, or None after a failure it has recorded."""
    engine = Engine(engine_path)
    if not engine.send(b"isready" + end) or \
            not engine.read_until(lambda lines: "readyok" in lines, time.monotonic() + WAIT):
        engine.close()
        fail("quit", end_name, f"`isready` not answered while the input was open; "
             f"once it was closed the engine printed {shown(engine.lines())}")
        return None
    engine.send(b"quit" + end)
    try:
        status = engine.proc.wait(timeout=WAIT)
    except subprocess.TimeoutExpired:
        status = engine.close()
        fail("quit", end_name, f"`quit` did not end the engine while its input was open; "
             f"closing the input ended it with status {status}")
        return None
    engine.read_until(lambda lines: False, time.monotonic() + WAIT)
    engine.close()
    if status != 0:
        fail("quit", end_name, f"exit status {status}")
    return engine.lines()


def eof_case(engine_path, data):
    """The replies to data written at once with the input then closed, and a last marker line if the engine did
    not end: a reader that never fails at the end of the input spins the main loop."""
    try:
        run = subprocess.run([engine_path], input=data, stdout=subprocess.PIPE, env=ENV, timeout=WAIT)
    except subprocess.TimeoutExpired as expired:
        printed = (expired.stdout or b"").decode("ascii", "replace").split("\n")[:-1]
        return printed + [f"<the engine did not end within {WAIT} s of its input closing>"]
    return run.stdout.decode("ascii", "replace").split("\n")[:-1]


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    engine_path = argv[1]

    # The `\n` forms, and the preconditions that make the comparisons mean something.
    start = eof_case(engine_path, b"isready\nfen\n")
    reference = session(engine_path, "\\n", b"\n")
    reference_quit = quit_case(engine_path, "\\n", b"\n")
    if reference is None or reference_quit is None:
        pass
    elif len(start) != 2 or start[0] != "readyok":
        fail("reference", "\\n", f"`isready` then `fen` printed {shown(start)}, not `readyok` and a FEN")
    elif any("info string refused" in line for line in reference):
        fail("reference", "\\n", f"the session printed a refusal: {shown(reference)}")
    elif reference.count("readyok") != 1 or sum(line.startswith("bestmove ") for line in reference) != 1:
        fail("reference", "\\n", f"the session did not print one `readyok` and one `bestmove`: {shown(reference)}")
    elif len(reference) < 2 or reference[1] == start[1]:
        fail("reference", "\\n", f"`fen` after `position startpos moves e2e4` printed {shown(reference[1:2])}, "
             f"the FEN of a fresh engine or no line")
    elif reference_quit != ["readyok"]:
        fail("reference", "\\n", f"`isready` then `quit` printed {shown(reference_quit)}, not `readyok` alone")
    if failures:
        for message in failures:
            print("FAIL", message, file=sys.stderr)
        return 1

    for end_name, end in ENDS:
        if end_name != "\\n":
            replies = session(engine_path, end_name, end)
            if replies is not None and replies != reference:
                fail("session", end_name, f"replies {shown(replies)}, not the `\\n` form's {shown(reference)}")

            replies = quit_case(engine_path, end_name, end)
            if replies is not None and replies != reference_quit:
                fail("quit", end_name, f"replies {shown(replies)}, not the `\\n` form's {shown(reference_quit)}")

        replies = eof_case(engine_path, b"isready" + end + b"fen" + end)
        if replies != start:
            fail("eof", end_name, f"replies {shown(replies)}, not the `\\n` form's {shown(start)}")

        replies = eof_case(engine_path, b"isready" + end + b"fen")
        if replies != start:
            fail("eof-bare", end_name, f"replies {shown(replies)}, not the `\\n` form's {shown(start)}")

    for message in failures:
        print("FAIL", message, file=sys.stderr)
    if failures:
        return 1
    print(f"test_uci_line_ends: session, quit, eof and eof-bare answer alike in {len(ENDS)} line ends")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
