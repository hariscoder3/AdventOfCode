import re
from fractions import Fraction
from pathlib import Path

AT = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
OFFSET = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse(lines):
    rules = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if m := AT.match(line):
            name, x, y = m.groups()
            rules[name] = ("at", int(x), int(y))
        elif m := OFFSET.match(line):
            name, dx, dy, base = m.groups()
            rules[name] = ("offset", int(dx), int(dy), base)
        elif m := BETWEEN.match(line):
            name, a, b = m.groups()
            rules[name] = ("between", a, b)
        else:
            raise ValueError(f"can't read line: {line}")
    return rules


def locate(rules, target):
    known = {}

    def find(name):
        # Work out a location, first working out any locations it depends on.
        # Uses an explicit stack so long chains don't hit Python's recursion limit.
        stack = [name]
        while stack:
            current = stack[-1]
            if current in known:
                stack.pop()
                continue
            rule = rules[current]
            needs = {"at": [], "offset": [rule[-1]], "between": list(rule[1:])}[rule[0]]
            missing = [n for n in needs if n not in known]
            if missing:
                stack.extend(missing)
                continue
            if rule[0] == "at":
                known[current] = (Fraction(rule[1]), Fraction(rule[2]))
            elif rule[0] == "offset":
                bx, by = known[rule[3]]
                known[current] = (bx + rule[1], by + rule[2])
            else:
                (ax, ay), (bx, by) = known[rule[1]], known[rule[2]]
                known[current] = ((ax + bx) / 2, (ay + by) / 2)
            stack.pop()
        return known[name]

    return find(target)


def fmt(value):
    return str(value.numerator) if value.denominator == 1 else str(float(value))


def solve(lines):
    x, y = locate(parse(lines), "SHOVEL")
    return f"{fmt(x)},{fmt(y)}"


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text().splitlines()))
