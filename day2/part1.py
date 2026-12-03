from pathlib import Path

COLORS = "roygbv"


def solve(program):
    position = 0  # index into COLORS; the robot starts on red
    total = 0
    for color in program.strip():
        target = COLORS.index(color)
        distance = (target - position) % 6 or 6
        total += distance
        position = target
    return total


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text()))
