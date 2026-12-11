import sys, itertools, heapq
from collections import deque

def normalize(grid):
    w=max(len(r) for r in grid)
    return [list(r)+['#']*(w-len(r)) for r in grid]

def parse(text):
    regions=[]
    for block in text.strip().split("\n\n"):
        if not block.strip(): continue
        grid=[list(l.rstrip("\n")) for l in block.splitlines() if l.strip()!='']
        regions.append(normalize(grid))
    return regions

def bfs_dist(grid, start):
    R=len(grid); C=len(grid[0])
    dist={start:0}
    q=deque([start])
    while q:
        r,c=q.popleft()
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr,nc=r+dr,c+dc
            if 0<=nr<R and 0<=nc<C and grid[nr][nc]!='#' and (nr,nc) not in dist:
                dist[(nr,nc)]=dist[(r,c)]+1
                q.append((nr,nc))
    return dist

def min_assignment(dist_matrix):
    # dist_matrix[i][j] = distance robot i -> shelter j, or None
    k=len(dist_matrix)
    if k==0: return 0
    # DP over subsets: dp[mask] = min cost assigning first popcount(mask) robots
    INF=10**18
    dp=[INF]*(1<<k)
    dp[0]=0
    for mask in range(1<<k):
        i=bin(mask).count("1")  # next robot index
        if i>=k: continue
        if dp[mask]==INF: continue
        for j in range(k):
            if mask>>j & 1: continue
            d=dist_matrix[i][j]
            if d is None: continue
            nmask=mask|(1<<j)
            if dp[mask]+d < dp[nmask]:
                dp[nmask]=dp[mask]+d
    ans=dp[(1<<k)-1]
    return None if ans>=INF//2 else ans

def solve_component(grid, comp_cells, robots, shelters):
    """robots/shelters are lists of positions within this component. Return min total moves."""
    k=len(robots)
    if k==0:
        return 0
    if k!=len(shelters):
        raise ValueError(f"component has {k} robots but {len(shelters)} shelters: {robots} vs {shelters}")
    if k==1:
        d=bfs_dist(grid, robots[0])
        if shelters[0] not in d:
            raise ValueError("robot cannot reach shelter")
        return d[shelters[0]]
    # Precompute distances from every walkable cell in component to each shelter
    # dist_to_shelter[j][cell]
    dist_to_shelter=[]
    for s in shelters:
        dist_to_shelter.append(bfs_dist(grid, s))
    # heuristic: min assignment from a tuple of positions to shelters
    from functools import lru_cache
    def heuristic(pos_tuple):
        # pos_tuple sorted tuple of positions
        mat=[[dist_to_shelter[j].get(p) for j in range(k)] for p in pos_tuple]
        v=min_assignment(mat)
        return v if v is not None else 10**9
    start=tuple(sorted(robots))
    goal=tuple(sorted(shelters))
    # A* / Dijkstra over joint states (robots indistinguishable -> sorted tuple)
    # g score dict, heap (f, g, state)
    h0=heuristic(start)
    heap=[(h0,0,start)]
    best={start:0}
    nodes=0
    while heap:
        f,g,state=heapq.heappop(heap)
        if best.get(state,10**18)!=g:
            continue
        nodes+=1
        if state==goal:
            return g
        occupied=set(state)
        # generate moves: for each distinct position, move to neighbour
        for idx,pos in enumerate(state):
            r,c=pos
            for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                nr,nc=r+dr,c+dc
                np=(nr,nc)
                if np in occupied: continue
                if not (0<=nr<len(grid) and 0<=nc<len(grid[0])): continue
                if grid[nr][nc]=='#': continue
                lst=list(state)
                lst[idx]=np
                ns=tuple(sorted(lst))
                ng=g+1
                if ng < best.get(ns,10**18):
                    best[ns]=ng
                    h=heuristic(ns)
                    heapq.heappush(heap,(ng+h,ng,ns))
        if nodes>2000000:
            raise RuntimeError(f"joint search exceeded 2M nodes for component with {k} robots, {len(comp_cells)} cells; state space too large")
    raise ValueError("no solution for component")

def solve_region(grid):
    grid=normalize(grid)
    R=len(grid); C=len(grid[0])
    robots=[]; shelters=[]
    for r in range(R):
        for c in range(C):
            if grid[r][c]=='@': robots.append((r,c))
            if grid[r][c]=='S': shelters.append((r,c))
    # components of walkable cells
    seen=set(); total=0; details=[]
    for r in range(R):
        for c in range(C):
            if grid[r][c]=='#' or (r,c) in seen: continue
            comp=set(); q=deque([(r,c)]); seen.add((r,c))
            while q:
                x=q.popleft(); comp.add(x)
                for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    nr,nc=x[0]+dr,x[1]+dc
                    if 0<=nr<R and 0<=nc<C and grid[nr][nc]!='#' and (nr,nc) not in seen:
                        seen.add((nr,nc)); q.append((nr,nc))
            crobots=[p for p in robots if p in comp]
            cshelters=[p for p in shelters if p in comp]
            if not crobots and not cshelters:
                continue
            cost=solve_component(grid, comp, crobots, cshelters)
            details.append((len(crobots), cost))
            total+=cost
    return total, details

def solve_text(text):
    regions=parse(text)
    prod=1; per=[]
    for grid in regions:
        t,details=solve_region(grid)
        per.append(t); prod*=t
    return per, prod

EXAMPLE="""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

if __name__=="__main__":
    if len(sys.argv)>1:
        with open(sys.argv[1]) as f: text=f.read()
        per,prod=solve_text(text)
        for i,t in enumerate(per): print(f"region {i+1}: {t}")
        print(f"product={prod}")
    else:
        per,prod=solve_text(EXAMPLE)
        print(f"example per-region={per} expected=[28,36,48] match={per==[28,36,48]}")
        print(f"example product={prod} expected=48384 match={prod==48384}")
