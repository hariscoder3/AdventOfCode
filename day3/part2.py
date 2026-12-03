from pathlib import Path


def solve(lines):
    grid = [line for line in lines if line.strip()]
    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]
    tree_set = set(trees)

    count = 0
    # Treat every ordered pair of trees (a, b) as one edge of a square.
    # Turning the edge a->b by 90 degrees gives the other two corners.
    for ar, ac in trees:
        for br, bc in trees:
            if (ar, ac) == (br, bc):
                continue
            dr, dc = br - ar, bc - ac
            if (br - dc, bc + dr) in tree_set and (ar - dc, ac + dr) in tree_set:
                count += 1
    # Each square is found once from each of its 4 edges.
    return count // 4


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text().splitlines()))
