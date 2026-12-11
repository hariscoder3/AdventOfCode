import sys, heapq
from collections import deque

# Reuse parsing from part 1 solver
sys.path.insert(0, "/home/hatch/workspace/aoc2026/day10")
from part1 import parse, normalize, bfs_dist

DIRS={'U':(-1,0),'D':(1,0),'L':(0,-1),'R':(0,1)}
DIR_LIST=['U','D','L','R']

def solve_region_broadcast(grid):
    grid=normalize(grid)
    R=len(grid); C=len(grid[0])
    robots=[]; shelters=[]
    for r in range(R):
        for c in range(C):
            if grid[r][c]=='@': robots.append((r,c))
            if grid[r][c]=='S': shelters.append((r,c))
    if not robots:
        return 0, ""
    # components
    seen=set(); comp_of={}
    comps=[]
    for r in range(R):
        for c in range(C):
            if grid[r][c]=='#' or (r,c) in seen: continue
            comp=set(); q=deque([(r,c)]); seen.add((r,c))
            while q:
                x=q.popleft(); comp.add(x); comp_of[x]=len(comps)
                for dr,dc in DIRS.values():
                    nr,nc=x[0]+dr,x[1]+dc
                    if 0<=nr<R and 0<=nc<C and grid[nr][nc]!='#' and (nr,nc) not in seen:
                        seen.add((nr,nc)); q.append((nr,nc))
            comps.append(comp)
    # target shelter per position (if its component has exactly 1 shelter)
    shelter_of_comp={}
    for i,comp in enumerate(comps):
        ss=[p for p in shelters if p in comp]
        shelter_of_comp[i]=ss[0] if len(ss)==1 else None
    # distance maps: dist to each shelter
    dist_to_shelter=[bfs_dist(grid,s) for s in shelters]
    # For heuristic: for a position, distance to its component's shelter if unique, else min over shelters in comp
    def h_of_pos(pos):
        ci=comp_of.get(pos)
        if ci is None: return 10**9
        target=shelter_of_comp[ci]
        if target is not None:
            d=bfs_dist_cache.get((target,pos))
            return d
        # shared component: min distance to any shelter in that component
        return min((dist_to_shelter[j].get(pos,10**9) for j,s in enumerate(shelters) if s in comps[ci]), default=10**9)
    # cache BFS distances from each unique shelter (we already have dist_to_shelter, invert: dist from shelter)
    # bfs_dist(grid, shelter) gives dist[shelter][pos], so h_of_pos can use that directly
    def heuristic(state):
        # state: sorted tuple of positions
        best=0
        for pos in state:
            ci=comp_of[pos]
            target=shelter_of_comp[ci]
            if target is not None:
                # find shelter index
                si=shelters.index(target)
                d=dist_to_shelter[si].get(pos,10**9)
            else:
                d=min((dist_to_shelter[j].get(pos,10**9) for j,s in enumerate(shelters) if comp_of.get(s)==ci), default=10**9)
            if d>best: best=d
        return best
    # Precompute next cell for every walkable cell and direction (ignoring other robots)
    # next_cell[(r,c),d] = destination or same cell if wall
    def intended(pos, d):
        dr,dc=DIRS[d]
        nr,nc=pos[0]+dr,pos[1]+dc
        if 0<=nr<R and 0<=nc<C and grid[nr][nc]!='#':
            return (nr,nc)
        return pos
    # Check if any component has >1 robot: then collisions matter
    multi = any(sum(1 for p in robots if p in comp)>1 for comp in comps)
    def transition(state, d):
        # state sorted tuple
        dests=[intended(p,d) for p in state]
        if not multi:
            return tuple(sorted(dests))
        # shared-component collision resolution:
        # robots that intend to stay are blockers; robots targeting same cell block each other;
        # propagate blocking iteratively. Chains and cycles of moving robots are allowed.
        n=len(state)
        blocked=[False]*n
        # initial: dest == pos (wall) -> staying, but that's not "blocked" in the sense of preventing others?
        # A robot staying because of wall occupies its cell, so anyone targeting it is blocked.
        staying=[dests[i]==state[i] for i in range(n)]
        # iterative
        changed=True
        while changed:
            changed=False
            # target collision: >1 robot targeting same non-stay cell
            from collections import Counter
            cnt=Counter(dests[i] for i in range(n) if not blocked[i] and dests[i]!=state[i])
            for i in range(n):
                if blocked[i] or dests[i]==state[i]: continue
                if cnt[dests[i]]>1:
                    blocked[i]=True; staying[i]=True; changed=True
            # target occupied by a staying robot
            occ={}
            for i in range(n):
                if staying[i]:
                    occ[state[i]]=i
            for i in range(n):
                if blocked[i] or dests[i]==state[i]: continue
                if dests[i] in occ:
                    blocked[i]=True; staying[i]=True; changed=True
        return tuple(sorted(state[i] if blocked[i] else dests[i] for i in range(n)))
    start=tuple(sorted(robots))
    goal=tuple(sorted(shelters))
    if start==goal:
        return 0, ""
    # A* (uniform cost, heuristic = max remaining distance, admissible)
    # heap elements: (f, g, state, path)
    # path stored only for small examples; for large inputs storing path per node is expensive.
    # Use parent pointers instead.
    parent={start: (None, None)}  # state -> (prev_state, dir)
    best={start:0}
    heap=[(heuristic(start),0,start)]
    nodes=0
    while heap:
        f,g,state=heapq.heappop(heap)
        if best.get(state,10**18)!=g: continue
        nodes+=1
        if state==goal:
            # reconstruct path
            path=[]
            cur=state
            while parent[cur][0] is not None:
                prev,dd=parent[cur]
                path.append(dd); cur=prev
            path.reverse()
            return g, ''.join(path)
        for d in DIR_LIST:
            ns=transition(state,d)
            if ns==state: continue
            ng=g+1
            if ng < best.get(ns,10**18):
                best[ns]=ng
                parent[ns]=(state,d)
                heapq.heappush(heap,(ng+heuristic(ns),ng,ns))
        if nodes>5000000:
            raise RuntimeError(f"broadcast search exceeded 5M nodes; region has {len(robots)} robots, components {[len(c) for c in comps]}")
    raise ValueError("no broadcast solution for region")

def solve_text(text):
    regions=parse(text)
    prod=1; per=[]; paths=[]
    for grid in regions:
        t,path=solve_region_broadcast(grid)
        per.append(t); paths.append(path); prod*=t
    return per, paths, prod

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
        per,paths,prod=solve_text(text)
        for i,(t,p) in enumerate(zip(per,paths)): print(f"region {i+1}: {t}  path={p}")
        print(f"product={prod}")
    else:
        per,paths,prod=solve_text(EXAMPLE)
        print(f"example per-region={per} expected=[21,16,34] match={per==[21,16,34]}")
        print(f"example paths={paths}")
        print(f"example product={prod} expected=11424 match={prod==11424}")
