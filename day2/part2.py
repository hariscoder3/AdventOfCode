from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def distance(current, target):
    return (target - current) % 6 or 6


def solve(program):
    remaining = Counter(COLORS.index(c) for c in program.strip())
    position = 0  # the robot starts on red
    total = 0
    for _ in range(sum(remaining.values())):
        # Pick the color still available that moves the robot the furthest.
        target = max(
            (color for color in remaining if remaining[color] > 0),
            key=lambda color: distance(position, color),
        )
        total += distance(position, target)
        remaining[target] -= 1
        position = target
    return total


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text()))
