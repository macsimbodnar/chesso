#!/usr/bin/env python3
"""S423: lines of code and comment in the engine's sources, by file, at a commit.

    python3 -I -B adocs/data/S423_lines.py [--rev REV] [--owner BRANCH]

Reads every file git tracks under src/ at REV (default HEAD) through `git show`,
never the working tree, and prints the commit it read. `openings.bin` is data
and is left out; `CMakeLists.txt` is counted with `#` comments.

A line is
  code     when anything but a comment and blanks is on it (a code line with a
           trailing comment is code);
  comment  when it holds comment text and no code;
  blank    otherwise.
Strings and character literals are read as code, so `//` inside one is not a
comment. Per file it also prints: comment lines naming an id of this project
(S123, DEC-123, INV-1, an audit finding F12), comment blocks (runs of comment
lines) of ten lines or more and the lines they hold, commented-out code (a
comment line ending in `;`, `{` or `}`, or opening with a C++ keyword and a
parenthesis), and the functions over 150 lines, found by brace matching on the
code with comments and literals blanked: a heuristic, not a parser.

With --owner BRANCH (the owner's `bitboard`) it counts that branch's src/ the
same way, and again only over the lines `git blame` dates to 2025 (author
time), the owner's style reference of DEC-408.
"""
import re
import subprocess
import sys

ID = re.compile(r"\b(S\d{3}|DEC-\d{3}|INV-\d+|F\d{2,3})\b")
COMMENTED_CODE = re.compile(r"(;|\{|\})\s*$|^\s*(if|for|while|return|switch|else)\b.*\(")


def git(*args):
    return subprocess.run(["git"] + list(args), check=True, stdout=subprocess.PIPE).stdout


def files_at(rev):
    names = git("ls-tree", "-r", "--name-only", rev, "--", "src/").decode().split("\n")
    return sorted(n for n in names if n and not n.endswith(".bin"))


def classify_c(text):
    """Per line: (has_code, has_comment), and the text with comments and the
    contents of literals blanked (line breaks kept)."""
    flags, code, _ = scan(text)
    return flags, code


def scan(text):
    """classify_c's two answers and a per-character mask, 1 inside a comment."""
    mask = bytearray(len(text))
    lines = text.split("\n")
    flags = [[False, False] for _ in lines]
    out = []
    i, n, line = 0, len(text), 0
    state = None
    while i < n:
        c = text[i]
        if c == "\n":
            out.append(c)
            line += 1
            i += 1
            if state == "line":
                state = None
            continue
        if state == "line":
            flags[line][1] = True
            mask[i] = 1
            out.append(" ")
            i += 1
            continue
        if state == "block":
            flags[line][1] = True
            mask[i] = 1
            if text.startswith("*/", i):
                state = None
                mask[i + 1] = 1
                out.append("  ")
                i += 2
            else:
                out.append(" ")
                i += 1
            continue
        if text.startswith("//", i) or text.startswith("/*", i):
            state = "line" if text[i + 1] == "/" else "block"
            flags[line][1] = True
            mask[i] = mask[i + 1] = 1
            out.append("  ")
            i += 2
            continue
        raw = re.match(r'R"([^(\s"\\]*)\(', text[i:i + 20]) if c == "R" else None
        if raw and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")):
            end = text.find(")" + raw.group(1) + '"', i)
            end = n if end < 0 else end + len(raw.group(1)) + 2
            for k in range(i, end):
                if text[k] == "\n":
                    out.append("\n")
                    line += 1
                else:
                    flags[line][0] = True
                    out.append(" ")
            i = end
            continue
        if c in "\"'" and not (c == "'" and i > 0 and text[i - 1].isalnum()):
            flags[line][0] = True
            out.append(c)
            i += 1
            while i < n and text[i] != c and text[i] != "\n":
                step = 2 if text[i] == "\\" else 1
                out.append(" " * step)
                i += step
            if i < n and text[i] == c:
                out.append(c)
                i += 1
            continue
        if not c.isspace():
            flags[line][0] = True
        out.append(c)
        i += 1
    return flags, "".join(out), mask


def classify_hash(text):
    flags = []
    for raw in text.split("\n"):
        stripped = raw.strip()
        flags.append([bool(stripped) and not stripped.startswith("#"), stripped.startswith("#")])
    return flags, text


def functions(code):
    """(first line, last line, name) of each function body by brace matching;
    1-based. A heuristic over code with comments and literals blanked."""
    found, stack, head, head_start = [], [], [], None
    pp = False
    ctrl = re.compile(r"^(if|for|while|switch|catch|do|else|return|try)\b")
    for ln, s in enumerate(code.split("\n")):
        if pp or s.lstrip().startswith("#"):
            pp = s.rstrip().endswith("\\")
            continue
        for ch in s + "\n":
            if ch == "{":
                h = re.sub(r"\s+", " ", "".join(head)).strip()
                kind = "block"
                if re.search(r"\b(struct|class|union|enum|namespace)\b[^()]*$", h) or h.startswith("extern"):
                    kind = "type"
                elif (h and "(" in h and not ctrl.match(h) and not h.endswith("=")
                      and re.search(r"\)\s*(const)?\s*(noexcept)?\s*(->[^{]*)?$", h)
                      and "=" not in h.split("(")[0]
                      and not re.search(r"\[[^\]]*\]\s*\(", h)
                      and not any(k == "func" for k, _, _ in stack)):
                    kind = "func"
                name = ""
                if kind == "func":
                    m = re.search(r"(operator\s*[^\s(]+|[\w:~]+)\s*\(", h)
                    name = m.group(1) if m else "?"
                stack.append((kind, head_start if head_start is not None else ln, name))
                head, head_start = [], None
            elif ch == "}":
                if stack:
                    kind, start, name = stack.pop()
                    if kind == "func":
                        found.append((start + 1, ln + 1, name))
                head, head_start = [], None
            elif ch == ";":
                head, head_start = [], None
            else:
                if not ch.isspace() and head_start is None:
                    head_start = ln
                if head_start is not None:
                    head.append(ch)
    return found


def count(text, path, keep=None):
    """Counts for one file; `keep` is a per-line mask (None: every line)."""
    if text.endswith("\n"):
        text = text[:-1]
    hashy = path.endswith("CMakeLists.txt")
    flags, code = (classify_hash if hashy else classify_c)(text)
    lines = text.split("\n")
    r = dict(total=0, code=0, comment=0, blank=0, id_lines=0, commented_code=0,
             big_blocks=0, big_block_lines=0, largest_block=(0, 0))
    comment_lines = []
    for k, (has_code, has_comment) in enumerate(flags):
        if keep is not None and not keep[k]:
            continue
        r["total"] += 1
        if has_code:
            r["code"] += 1
        elif has_comment:
            r["comment"] += 1
            comment_lines.append(k)
            if ID.search(lines[k]):
                r["id_lines"] += 1
            body = re.sub(r"^\s*(//+|/\*+|\*+/?|#)", "", lines[k]).rstrip()
            if body.strip() and COMMENTED_CODE.search(body) and not body.rstrip().endswith("*/"):
                r["commented_code"] += 1
        else:
            r["blank"] += 1
    blocks = []
    for k in comment_lines:
        if blocks and blocks[-1][1] == k - 1:
            blocks[-1][1] = k
        else:
            blocks.append([k, k])
    for a, b in blocks:
        size = b - a + 1
        if size >= 10:
            r["big_blocks"] += 1
            r["big_block_lines"] += size
        if size > r["largest_block"][1]:
            r["largest_block"] = (a + 1, size)
    r["long_functions"] = [] if hashy else [
        (a, b, name) for a, b, name in functions(code) if b - a + 1 > 150]
    return r


def blame_2025(rev, path):
    """Per line of `path` at `rev`: True when its author time is in 2025."""
    out = git("blame", "--line-porcelain", rev, "--", path).decode("utf-8", "replace")
    years, current = [], None
    for raw in out.split("\n"):
        if raw.startswith("author-time "):
            current = int(raw.split()[1])
        elif raw.startswith("\t"):
            years.append(current)
    import time
    return [time.gmtime(t).tm_year == 2025 for t in years]


def table(rev, title, mask_2025=False):
    sha = git("rev-parse", rev).decode().strip()
    print("%s: %s %s" % (title, rev, sha))
    cols = ("total", "code", "comment", "blank", "id_lines", "commented_code", "big_blocks", "big_block_lines")
    print("%-28s %s  com%%  largest_block" % ("file", " ".join("%8s" % c[:8] for c in cols)))
    sums = dict.fromkeys(cols, 0)
    longs = []
    for path in files_at(rev):
        text = git("show", "%s:%s" % (rev, path)).decode("utf-8", "replace")
        keep = blame_2025(rev, path) if mask_2025 else None
        r = count(text, path, keep)
        for c in cols:
            sums[c] += r[c]
        share = 100.0 * r["comment"] / max(1, r["code"] + r["comment"])
        lb = r["largest_block"]
        print("%-28s %s  %4.1f  %s" % (path[4:], " ".join("%8d" % r[c] for c in cols), share,
                                      "%d lines at %d" % (lb[1], lb[0]) if lb[1] else "-"))
        longs += [(path, a, b, name) for a, b, name in r["long_functions"]]
    share = 100.0 * sums["comment"] / max(1, sums["code"] + sums["comment"])
    print("%-28s %s  %4.1f" % ("TOTAL", " ".join("%8d" % sums[c] for c in cols), share))
    if not mask_2025:
        print("functions over 150 lines (brace matching):")
        for path, a, b, name in longs:
            print("  %s:%d-%d %s %d lines" % (path, a, b, name, b - a + 1))


def main(argv):
    rev, owner = "HEAD", None
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--rev":
            rev = args.pop(0)
        elif a == "--owner":
            owner = args.pop(0)
        else:
            raise SystemExit(__doc__)
    table(rev, "src/ at")
    if owner:
        print()
        table(owner, "owner's src/ at")
        print()
        table(owner, "owner's src/, lines blamed to 2025 only, at", mask_2025=True)


if __name__ == "__main__":
    main(sys.argv[1:])
