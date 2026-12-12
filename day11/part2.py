import re
from pathlib import Path

ADD = re.compile(r"^acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$")
SUB = re.compile(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$")


def parse(lines):
    prog = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        m = ADD.match(line)
        if m:
            prog.append(("add", int(m.group(1)), m.group(2), int(m.group(3)) if m.group(3) else None))
            continue
        m = SUB.match(line)
        if m:
            prog.append(("sub", int(m.group(1)), m.group(2), int(m.group(3)) if m.group(3) else None))
            continue
        raise ValueError(line)
    return prog


def merge_sorted(a, b):
    out = []
    i = j = 0

    def push(iv):
        lo, hi = iv
        if out and lo <= out[-1][1] + 1:
            if hi > out[-1][1]:
                out[-1][1] = hi
        else:
            out.append([lo, hi])

    while i < len(a) or j < len(b):
        if j >= len(b) or (i < len(a) and a[i][0] <= b[j][0]):
            push(a[i])
            i += 1
        else:
            push(b[j])
            j += 1
    return [(lo, hi) for lo, hi in out]


def clip(intervals, lo, hi):
    out = []
    for a, b in intervals:
        a2 = a if lo is None else max(a, lo)
        b2 = b if hi is None else min(b, hi)
        if a2 <= b2:
            out.append((a2, b2))
    return out


def preimage(prog, target):
    cur = [(target, target)]
    for kind, x, op, y in reversed(prog):
        if kind == "add":
            h_inv = [(lo - x, hi - x) for lo, hi in cur]
        else:
            h_inv = [(x - hi, x - lo) for lo, hi in reversed(cur)]
        if op is None:
            cur = h_inv
        else:
            if op == "<":
                cond = (None, y - 1)
                not_cond = (y, None)
            else:
                cond = (y + 1, None)
                not_cond = (None, y)
            cur = merge_sorted(clip(h_inv, *cond), clip(cur, *not_cond))
    return cur


prog = parse(Path(__file__).with_name("input.txt").read_text().splitlines())
intervals = preimage(prog, 2026)
print(sum(hi - lo + 1 for lo, hi in intervals))
