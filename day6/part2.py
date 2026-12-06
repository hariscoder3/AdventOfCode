from collections import deque
from pathlib import Path

from part1 import parse

TARGETS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
FIND = 2026


def distances(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in graph[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist


def layout(graph):
    """Give every light (row, col) coordinates in some orientation."""
    corners = [node for node in graph if len(graph[node]) == 2]
    a = corners[0]
    dist_a = distances(graph, a)
    side = max(dist_a.values()) // 2  # grid is (side+1) x (side+1)
    # A corner sharing an edge with corner a is exactly `side` steps away.
    b = next(c for c in corners if dist_a[c] == side)
    dist_b = distances(graph, b)
    # From corner a, a light at (r, c) is r + c steps away;
    # from corner b at (0, side) it is r + (side - c) steps away.
    return {
        node: ((dist_a[node] + dist_b[node] - side) // 2,
               (dist_a[node] - dist_b[node] + side) // 2)
        for node in graph
    }


# The 8 ways to rotate/flip a grid.
ORIENTATIONS = [
    lambda r, c: (r, c), lambda r, c: (r, -c), lambda r, c: (-r, c), lambda r, c: (-r, -c),
    lambda r, c: (c, r), lambda r, c: (c, -r), lambda r, c: (-c, r), lambda r, c: (-c, -r),
]


def solve(lines, targets=TARGETS, find=FIND):
    graph = parse(lines)
    pos = layout(graph)
    for turn in ORIENTATIONS:
        # Line up light 1 first, then check lights 2 and 3 also land correctly.
        x1, y1 = turn(*pos[1])
        dx, dy = targets[1][0] - x1, targets[1][1] - y1

        def place(node):
            x, y = turn(*pos[node])
            return x + dx, y + dy

        if all(place(node) == target for node, target in targets.items()):
            x, y = place(find)
            return f"{x},{y}"
    raise ValueError("no orientation fits")


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text().splitlines()))
