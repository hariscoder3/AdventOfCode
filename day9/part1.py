import sys
from collections import deque

SHAPES = {
    '|': frozenset({'N','S'}),
    '-': frozenset({'E','W'}),
    'F': frozenset({'S','E'}),
    '7': frozenset({'S','W'}),
    'L': frozenset({'N','E'}),
    'J': frozenset({'N','W'}),
}
DIRS = {'N':(-1,0,'S'), 'S':(1,0,'N'), 'E':(0,1,'W'), 'W':(0,-1,'E')}
BASE = {'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}

def solve(grid_lines):
    rows=len(grid_lines); cols=len(grid_lines[0])
    # possible sets: dict (r,c) -> set of chars, or '#' 
    poss={}
    for r in range(rows):
        for c in range(cols):
            ch=grid_lines[r][c]
            if ch=='#':
                poss[(r,c)]={'#'}
            elif ch=='.':
                poss[(r,c)]=set(SHAPES.keys())
            else:
                poss[(r,c)]={ch}
    # arc consistency iteration
    changed=True
    while changed:
        changed=False
        for r in range(rows):
            for c in range(cols):
                if grid_lines[r][c]=='#':
                    continue
                cur=poss[(r,c)]
                if len(cur)<=1:
                    # still need check neighbours? if singleton, its constraints already propagate via other cells reading it
                    pass
                new=set()
                for shape in cur:
                    ok=True
                    conns=SHAPES[shape]
                    for d,(dr,dc,opp) in DIRS.items():
                        nr,nc=r+dr,c+dc
                        want = d in conns
                        if not (0<=nr<rows and 0<=nc<cols):
                            # outside: must be False
                            if want:
                                ok=False; break
                            continue
                        nch=grid_lines[nr][nc]
                        if nch=='#':
                            if want:
                                ok=False; break
                            continue
                        # neighbour possible connection values toward us
                        vals=set()
                        for ns in poss[(nr,nc)]:
                            vals.add(opp in SHAPES[ns])
                        if vals=={True} and not want:
                            ok=False; break
                        if vals=={False} and want:
                            ok=False; break
                        # if both, no constraint
                    if ok:
                        new.add(shape)
                if new!=cur:
                    if not new:
                        print(f"EMPTY at {(r,c)} cur={cur}", file=sys.stderr)
                    poss[(r,c)]=new
                    changed=True
    # build result grid
    out=[]
    total=0
    deduced=0
    unknown=0
    for r in range(rows):
        row=''
        for c in range(cols):
            ch=grid_lines[r][c]
            if ch=='#':
                row+='#'
            elif ch!='.':
                row+=ch
                total+=BASE[ch]*(1+r+1000*c)
            else:
                s=poss[(r,c)]
                if len(s)==1:
                    sh=next(iter(s))
                    row+=sh
                    total+=BASE[sh]*(1+r+1000*c)
                    deduced+=1
                else:
                    row+='.'
                    unknown+=1
        out.append(row)
    return out,total,deduced,unknown,poss

examples=[
 ("""...#..
......
F...F.
L..7..
......
...#..""",
  """F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ""",290521),
 ("""F-7
|#|
L-J""",None,50104),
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
  """F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J""",1853455),
]

for i,(inp,exp,exp_total) in enumerate(examples):
    lines=inp.splitlines()
    out,total,ded,unk,poss=solve(lines)
    print(f"--- example {i+1} total={total} expected={exp_total} match_total={total==exp_total} deduced={ded} unknown={unk}")
    for row in out: print(row)
    if exp:
        print("expected:")
        for row in exp.splitlines(): print(row)
        print("match_board:", out==exp.splitlines())

if __name__ == "__main__" and len(sys.argv) > 1:
    with open(sys.argv[1]) as f:
        lines=[l.rstrip("\n") for l in f if l.strip()!='']
    out,total,ded,unk,poss=solve(lines)
    print("\n".join(out))
    print(f"deduced={ded} unknown={unk} total={total}")
