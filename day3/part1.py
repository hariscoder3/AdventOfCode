from pathlib import Path


def solve(lines):
    grid = [line for line in lines if line.strip()]
    trees = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"}

    count = 0
    for r, row in enumerate(grid):
        cols = [c for c, ch in enumerate(row) if ch == "#"]
        # Any two trees in the same row form the top edge of a possible square.
        for i, left in enumerate(cols):
            for right in cols[i + 1:]:
                size = right - left
                if (r + size, left) in trees and (r + size, right) in trees:
                    count += 1
    return count


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text().splitlines()))
