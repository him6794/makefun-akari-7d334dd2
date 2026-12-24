import os, sys
sys.setrecursionlimit(10000)
I=os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('INPUT_DIR') or '/input'
O=os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('OUTPUT_DIR') or '/output'
def solve(board):
    R=len(board); C=len(board[0]) if R else 0
    white=[[ch=='.' for ch in row] for row in board]
    nums=[]
    for r in range(R):
        for c in range(C):
            if board[r][c].isdigit():
                nb=[(r+dr,c+dc) for dr,dc in ((-1,0),(1,0),(0,-1),(0,1)) if 0<=r+dr<R and 0<=c+dc<C and white[r+dr][c+dc]]
                nums.append((int(board[r][c]), nb))
    # segments: maximal white runs in rows and columns
    segs=[]
    for r in range(R):
        c=0
        while c<C:
            if white[r][c]:
                j=c
                while j<C and white[r][j]: j+=1
                segs.append([(r,cc) for cc in range(c,j)]); c=j
            else: c+=1
    for c in range(C):
        r=0
        while r<R:
            if white[r][c]:
                j=r
                while j<R and white[j][c]: j+=1
                segs.append([(rr,c) for rr in range(r,j)]); r=j
            else: r+=1
    # lighters per white cell: cells whose bulb would light it (itself + segment peers)
    lighters={}
    for r in range(R):
        for c in range(C):
            if white[r][c]:
                s=set([(r,c)])
                for dr,dc in ((-1,0),(1,0),(0,-1),(0,1)):
                    rr,cc=r+dr,c+dc
                    while 0<=rr<R and 0<=cc<C and white[rr][cc]:
                        s.add((rr,cc)); rr+=dr; cc+=dc
                lighters[(r,c)]=sorted(s)
    cells=[(r,c) for r in range(R) for c in range(C) if white[r][c]]
    def lit_cells(state):
        lit=set()
        for cell in cells:
            if state.get(cell)==1: lit.update(lighters[cell])
        return lit
    def propagate(state):
        lit=set()
        for cell in cells:
            if state.get(cell)==1: lit.update(lighters[cell])
        while True:
            changed=False
            # numbered cells
            for digit, nb in nums:
                bulbs=sum(1 for p in nb if state.get(p)==1)
                unk=[p for p in nb if p not in state]
                if bulbs>digit or bulbs+len(unk)<digit: return None
                if unk and (bulbs+len(unk)==digit or bulbs==digit):
                    v=1 if bulbs+len(unk)==digit else 0
                    for p in unk:
                        state[p]=v
                        if v: lit.update(lighters[p])
                    changed=True
            # segments: at most one bulb
            for seg in segs:
                bulbs=[p for p in seg if state.get(p)==1]
                if len(bulbs)>1: return None
                if bulbs:
                    for p in seg:
                        if p not in state: state[p]=0; changed=True
            # lighting
            for cell in cells:
                if cell in lit: continue
                cand=[]
                for p in lighters[cell]:
                    if p not in state:
                        cand.append(p)
                        if len(cand)>=2: break
                if not cand: return None
                if len(cand)==1:
                    state[cand[0]]=1; lit.update(lighters[cand[0]]); changed=True
            if not changed: return lit
    def search(state):
        lit=propagate(state)
        if lit is None: return None
        # pick unlit cell with fewest unknown lighters
        best=None; best_cand=None
        for cell in cells:
            if cell not in lit and state.get(cell)!=1:
                cand=[p for p in lighters[cell] if p not in state]
                if best_cand is None or len(cand)<len(best_cand):
                    best=cell; best_cand=cand
                    if len(cand)<=1: break
        if best is None:
            return state if all(p in state for p in cells) else state
        # Branch on which candidate lighter gets the bulb (propagate forces the rest).
        for p in best_cand:
            ns=dict(state); ns[p]=1
            res=search(ns)
            if res is not None: return res
        return None
    sol=search({})
    out=[]
    for r in range(R):
        row=[]
        for c in range(C):
            if white[r][c]: row.append('*' if sol.get((r,c))==1 else '.')
            else: row.append(board[r][c])
        out.append(''.join(row))
    return out
os.makedirs(O,exist_ok=True)
for f in sorted(os.listdir(I)):
    if not f.endswith('.in'): continue
    lines=open(I+'/'+f).read().splitlines()
    R,C=map(int,lines[0].split())
    board=lines[1:1+R]
    out=solve(board)
    open(O+'/'+f[:-3]+'.out','w').write('\n'.join(out)+'\n')
