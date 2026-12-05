import re
from pathlib import Path

from part1 import press

LIMIT = 9999  # the screen shows at most four digits


def reachable(buttons):
    seen = {0}
    stack = [0]
    while stack:
        value = stack.pop()
        for button in buttons:
            new = press(value, button)
            # A press that would need more than four digits does nothing.
            if new <= LIMIT and new not in seen:
                seen.add(new)
                stack.append(new)
    return seen


def solve(text):
    buttons = re.findall(r"\[(.*?)\]", text)
    return sum(reachable(buttons))


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text()))
