import sys, time
sys.setrecursionlimit(100000)
from collections import deque

SHAPES = {
    '|': frozenset({'N','S'}),
    '-': frozenset({'E','W'}),
    'F': frozenset({'S','E'}),
    '7': frozenset({'S','W'}),
    'L': frozenset({'N','E'}),
    'J': frozenset({'N','W'}),
}
DIRS = {'N':(-1,0), 'S':(1,0), 'E':(0,1), 'W':(0,-1)}
BASE = {'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
DIR_FROM_DELTA={(-1,0):'N',(1,0):'S',(0,1):'E',(0,-1):'W'}

def build(grid):
    R=len(grid); C=len(grid[0])
    verts={}
    for r in range(R):
        for c in range(C):
            if grid[r][c]!='#':
                verts[(r,c)]=len(verts)
    V=len(verts)
    edges=[]
    vert_edges=[[] for _ in range(V)]
    for (r,c),u in verts.items():
        for d,(dr,dc) in DIRS.items():
            nr,nc=r+dr,c+dc
            if (nr,nc) in verts:
                v=verts[(nr,nc)]
                if u<v:
                    ei=len(edges)
                    edges.append((u,v))
                    vert_edges[u].append(ei)
                    vert_edges[v].append(ei)
    return verts,vert_edges,edges

def shape_from_edges(grid, verts, vert_edges, edges, state):
    inv={v:k for k,v in verts.items()}
    out=[list(row) for row in grid]
    total=0
    for (r,c),u in verts.items():
        conns=set()
        for ei in vert_edges[u]:
            if state[ei]!=1: continue
            a,b=edges[ei]
            other=b if a==u else a
            orr,oc=inv[other]
            conns.add(DIR_FROM_DELTA[(orr-r,oc-c)])
        sh=None
        for s,cs in SHAPES.items():
            if cs==conns:
                sh=s; break
        if sh is None:
            raise ValueError(f"no shape at {(r,c)} conns={conns}")
        out[r][c]=sh
        total+=BASE[sh]*(1+r+1000*c)
    return [''.join(row) for row in out], total

class Solver:
    def __init__(self, grid):
        self.grid=grid
        self.verts,self.vert_edges,self.edges=build(grid)
        self.V=len(self.verts)
        self.E=len(self.edges)
        self.nodes=0
        self.init=[0]*self.E
        for (r,c),u in self.verts.items():
            ch=grid[r][c]
            if ch in SHAPES:
                conns=SHAPES[ch]
                for d,(dr,dc) in DIRS.items():
                    nr,nc=r+dr,c+dc
                    if (nr,nc) not in self.verts:
                        if d in conns:
                            raise ValueError(f"known {ch} at {(r,c)} connects outside/#")
                        continue
                    v=self.verts[(nr,nc)]
                    ei=self.edge_between(u,v)
                    self.init[ei]=1 if d in conns else -1
    def edge_between(self,u,v):
        for ei in self.vert_edges[u]:
            a,b=self.edges[ei]
            if (a==u and b==v) or (a==v and b==u):
                return ei
        raise KeyError

    def propagate(self, state):
        V=self.V; vert_edges=self.vert_edges; edges=self.edges
        while True:
            changed=False
            # --- degree constraints ---
            for u in range(V):
                inc=0; unk=[]
                for ei in vert_edges[u]:
                    s=state[ei]
                    if s==1: inc+=1
                    elif s==0: unk.append(ei)
                if inc>2: return False
                if inc+len(unk)<2: return False
                if inc==2 and unk:
                    for ei in unk: state[ei]=-1
                    changed=True
                elif inc+len(unk)==2 and unk:
                    for ei in unk: state[ei]=1
                    changed=True
            # --- IN-graph components: premature cycles + path-endpoint closing edge ---
            visited=bytearray(V)
            for start in range(V):
                if visited[start]: continue
                # BFS over IN edges only
                comp=[]; q=deque([start]); visited[start]=1
                indeg_map={}
                while q:
                    x=q.popleft(); comp.append(x)
                    deg=0
                    for ei in vert_edges[x]:
                        if state[ei]==1:
                            deg+=1
                            a,b=edges[ei]
                            y=b if a==x else a
                            if not visited[y]:
                                visited[y]=1; q.append(y)
                    indeg_map[x]=deg
                ecount=sum(indeg_map.values())//2
                if ecount==0: continue
                if all(d==2 for d in indeg_map.values()):
                    if len(comp)<V: return False
                    continue
                endpoints=[x for x,d in indeg_map.items() if d==1]
                if len(endpoints)!=2:
                    return False
                if len(comp)<V:
                    a,b=endpoints
                    for ei in vert_edges[a]:
                        x,y=edges[ei]
                        other=y if x==a else x
                        if other==b and state[ei]==0:
                            state[ei]=-1; changed=True
            # --- connectivity of possible (in or unknown) edges ---
            seen=bytearray(V); seen[0]=1; q=deque([0]); cnt=1
            while q:
                x=q.popleft()
                for ei in vert_edges[x]:
                    if state[ei]>=0:
                        a,b=edges[ei]
                        y=b if a==x else a
                        if not seen[y]:
                            seen[y]=1; cnt+=1; q.append(y)
            if cnt<V: return False
            if not changed:
                return True

    def choose_edge(self, state):
        best=None; best_score=None
        for u in range(self.V):
            unk=[]; inc=0
            for ei in self.vert_edges[u]:
                s=state[ei]
                if s==1: inc+=1
                elif s==0: unk.append(ei)
            if not unk: continue
            score=(0 if inc==1 else 1, len(unk))
            if best_score is None or score<best_score:
                best_score=score; best=unk[0]
        return best

    def search(self, state):
        self.nodes+=1
        if not self.propagate(state):
            return None
        if all(s!=0 for s in state):
            return state
        ei=self.choose_edge(state)
        if ei is None: return None
        for val in (1,-1):
            ns=state[:]; ns[ei]=val
            res=self.search(ns)
            if res is not None: return res
        return None

    def solve(self):
        res=self.search(self.init[:])
        if res is None: return None
        board,total=shape_from_edges(self.grid, self.verts, self.vert_edges, self.edges, res)
        return board,total,res

examples=[
 ("""...#..
......
F...F.
L..7..
......
...#..""",
  """F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ""",662985),
 ("""..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""",
  """F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J""",2663193),
]

if __name__=="__main__":
    if len(sys.argv)>1:
        with open(sys.argv[1]) as f:
            lines=[l.rstrip("\n") for l in f if l.strip()!='']
        t0=time.time()
        solver=Solver(lines)
        print(f"grid {len(lines)}x{len(lines[0])} verts={solver.V} edges={solver.E}", file=sys.stderr)
        res=solver.solve()
        if res is None:
            print("NO SOLUTION")
        else:
            board,total,_=res
            print("\n".join(board))
            print(f"nodes={solver.nodes} time={time.time()-t0:.2f}s total={total}")
    else:
        for i,(inp,exp,exp_total) in enumerate(examples):
            t0=time.time()
            solver=Solver(inp.splitlines())
            res=solver.solve()
            if res is None:
                print(f"example {i+1}: NO SOLUTION nodes={solver.nodes}")
            else:
                board,total,_=res
                print(f"example {i+1}: total={total} expected={exp_total} match={total==exp_total} board_match={board==exp.splitlines()} nodes={solver.nodes} time={time.time()-t0:.3f}s")
                for row in board: print(" ",row)
