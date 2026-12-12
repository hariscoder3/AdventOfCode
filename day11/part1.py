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


def run(prog, acc):
    for kind, x, op, y in prog:
        if op == "<" and not (acc < y):
            continue
        if op == ">" and not (acc > y):
            continue
        acc = acc + x if kind == "add" else x - acc
    return acc


prog = parse(Path(__file__).with_name("input.txt").read_text().splitlines())
print(run(prog, 2026))
