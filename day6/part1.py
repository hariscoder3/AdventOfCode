from collections import defaultdict, deque
from pathlib import Path


def parse(lines):
    graph = defaultdict(set)
    for line in lines:
        line = line.strip()
        if not line:
            continue
        light, others = line.split("-")
        for other in others.split(","):
            # Connections go both ways.
            graph[int(light)].add(int(other))
            graph[int(other)].add(int(light))
    return graph


def eccentricity(graph, start):
    """Largest number of wire steps from start to any other light."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in graph[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return max(dist.values())


def solve(lines):
    graph = parse(lines)
    # In a square grid the middle light is the one closest to every other
    # light: its furthest light (a corner) is nearer than for any other light.
    return min(graph, key=lambda node: eccentricity(graph, node))


if __name__ == "__main__":
    input_path = Path(__file__).parent / "input.txt"
    print("Answer:", solve(input_path.read_text().splitlines()))
