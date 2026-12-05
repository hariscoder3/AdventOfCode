import re
from pathlib import Path


def press(value, button):
    s = str(value)
    if button == "oct":
        return int(oct(value)[2:])
    if button == "bksp":
        return int(s[:-1]) if len(s) > 1 else 0
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        a, b = button.split("->")
        return int(s.replace(a, b))
    # A plain number: append it (or replace a 0).
    return int(button) if value == 0 else int(s + button)


def reachable(buttons, presses=3):
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(v, b) for v in frontier for b in buttons}
        seen |= frontier
    return seen


def solve(text):
    buttons = re.findall(r"\[(.*?)\]", text)
    return sum(reachable(buttons))


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text()))
