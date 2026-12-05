#!/usr/bin/env python3
"""The two nonces case 43 of tests/test_gate_script.sh plants, re-derived.

Case 43 needs two commits whose shas share their first seven hex digits: P6,
the parent `--build-parent` is asked about, and X7, another commit whose sha a
cached binary's `id name` carries. A seven-digit collision is 16^7 hashes away
for one fixed commit and too dear to search for inside the test, so both
commits are made deterministic -- `git commit-tree` over fixed trees with fixed
identities and dates -- and a nonce in each message is searched for here, a
birthday search over both at once: 2^16 candidates of each, about sixteen
expected pairs, the first taken in a fixed order (the smallest X7 nonce, then
the smallest P6 nonce for it). Stdlib only; 0.14 s on the workstation, the
pair found at the 1211th X7 candidate.

The objects are git's, written out by hand: a blob `blob <n>\\0<bytes>`, a tree
of `<mode> <name>\\0<20-byte id>` entries, a commit as `git commit-tree -m`
writes it (the message followed by one newline). The test asserts the property
itself -- P6 and X7 different, their first seven digits equal -- so a git that
writes either commit otherwise fails that precondition loudly rather than
planting a pair that does not collide. Rerun this and copy the two numbers into
the test's `nonce_p6` and `nonce_x7` whenever either commit's template moves on
either side (DEC-142).

    python3 adocs/data/S350_prefix_pair.py
"""
import hashlib
import sys

IDENT = "smoke <smoke@example.invalid> 1700000000 +0000"
N = 1 << 16


def obj(kind, body):
    return hashlib.sha1(b"%s %d\0" % (kind, len(body)) + body).digest()


def tree(entries):
    # entries: (mode, name, raw id); git sorts by name, and these are single
    # entries, so no ordering question arises.
    return obj(b"tree", b"".join(m + b" " + n + b"\0" + i for m, n, i in entries))


def commit(tree_id, message, parent=None):
    body = "tree %s\n" % tree_id.hex()
    if parent:
        body += "parent %s\n" % parent
    body += "author %s\ncommitter %s\n\n%s\n" % (IDENT, IDENT, message)
    return obj(b"commit", body.encode()).hex()


def p6_message(i):
    return "P6, the parent, nonce %d\n\nBench: 12345" % i


def x7_message(j):
    return "X7, another commit sharing P6's first seven hex digits, nonce %d" % j


def main():
    src = tree([(b"100644", b"total", obj(b"blob", b"12345\n"))])
    root = tree([(b"40000", b"src", src)])
    first = {}
    for i in range(N):
        first.setdefault(commit(root, p6_message(i))[:7], i)
    for j in range(N):
        x7 = commit(root, x7_message(j))
        i = first.get(x7[:7])
        if i is not None:
            p6 = commit(root, p6_message(i))
            print("tree    %s" % root.hex())
            print("nonce_p6=%d  P6 %s" % (i, p6))
            print("nonce_x7=%d  X7 %s" % (j, x7))
            return 0
    print("no pair among %d of each" % N, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
