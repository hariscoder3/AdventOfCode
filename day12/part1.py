import heapq
import re
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

INF = float("inf")


def parse(text):
    lines = text.splitlines()
    rooms = {}
    i = 0
    while i < len(lines):
        m = re.match(r'Room "(.)":', lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        i += 1
        while not lines[i].strip():
            i += 1
        n = len(lines[i])
        rec = lines[i:i + n]
        i += n
        while not lines[i].strip():
            i += 1
        mun = lines[i:i + n]
        i += n
        rooms[name] = (rec, mun)
    return rooms


def bfs(grid, sources):
    n = len(grid)
    dist = [[INF] * n for _ in range(n)]
    q = deque()
    for r, c in sources:
        dist[r][c] = 0
        q.append((r, c))
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == "." and dist[nr][nc] == INF:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))
    return dist


def base_room(grid):
    n = len(grid)
    mid = n // 2
    doors = [(0, mid), (mid, n - 1), (n - 1, mid), (mid, 0)]
    left = [(r, 0) for r in range(n) if grid[r][0] == "."]
    right = [(r, n - 1) for r in range(n) if grid[r][n - 1] == "."]
    d = [[INF] * 4 for _ in range(4)]
    for x, (r, c) in enumerate(doors):
        dist = bfs(grid, [(r, c)])
        for y, (r2, c2) in enumerate(doors):
            d[x][y] = dist[r2][c2]
    dl = bfs(grid, left)
    dr = bfs(grid, right)
    lc = tuple(dl[r][c] for r, c in doors)
    rc = tuple(dr[r][c] for r, c in doors)
    lr = min([dl[r][c] for r, c in right], default=INF)
    return tuple(map(tuple, d)), lc, rc, lr


def dijkstra(adj, init):
    dist = {}
    heap = []
    for node, d in init.items():
        if d < INF:
            heap.append((d, node))
    heapq.heapify(heap)
    while heap:
        d, u = heapq.heappop(heap)
        if u in dist:
            continue
        dist[u] = d
        for v, w in adj[u]:
            if v not in dist:
                heapq.heappush(heap, (d + w, v))
    return dist


def solve(text, start, levels):
    rooms = parse(text)
    n = len(rooms[start][0])
    mid = n // 2

    @lru_cache(maxsize=None)
    def info(name, level):
        if level == 0:
            return base_room(rooms[name][1])
        rec = rooms[name][0]
        kids = [[info(rec[i][j], level - 1) for j in range(n)] for i in range(n)]
        node = lambda i, j, d: (i * n + j) * 4 + d
        adj = [[] for _ in range(n * n * 4)]
        for i in range(n):
            for j in range(n):
                dm = kids[i][j][0]
                for x in range(4):
                    for y in range(4):
                        if x != y and dm[x][y] < INF:
                            adj[node(i, j, x)].append((node(i, j, y), dm[x][y]))
                if j + 1 < n:
                    adj[node(i, j, 1)].append((node(i, j + 1, 3), 1))
                    adj[node(i, j + 1, 3)].append((node(i, j, 1), 1))
                if i + 1 < n:
                    adj[node(i, j, 2)].append((node(i + 1, j, 0), 1))
                    adj[node(i + 1, j, 0)].append((node(i, j, 2), 1))
        doors = [node(0, mid, 0), node(mid, n - 1, 1), node(n - 1, mid, 2), node(mid, 0, 3)]
        d = tuple(
            tuple(dijkstra(adj, {doors[x]: 0}).get(doors[y], INF) for y in range(4))
            for x in range(4)
        )
        initl = {node(i, 0, x): kids[i][0][1][x] for i in range(n) for x in range(4)}
        initr = {node(i, n - 1, x): kids[i][n - 1][2][x] for i in range(n) for x in range(4)}
        dl = dijkstra(adj, initl)
        dr = dijkstra(adj, initr)
        lc = tuple(dl.get(doors[x], INF) for x in range(4))
        rc = tuple(dr.get(doors[x], INF) for x in range(4))
        lr = min((dl[v] + dr[v] for v in dl if v in dr), default=INF)
        return d, lc, rc, lr

    return info(start, levels)[3]


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(path.read_text(), "T", 9))
