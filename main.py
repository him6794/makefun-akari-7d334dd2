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
                nb=[(r+dr)*C+(c+dc) for dr,dc in ((-1,0),(1,0),(0,-1),(0,1)) if 0<=r+dr<R and 0<=c+dc<C and white[r+dr][c+dc]]
                nums.append((int(board[r][c]), nb))
    # segments: maximal white runs in rows and columns
    segs=[]; row_seg_of={}; col_seg_of={}
    for r in range(R):
        c=0
        while c<C:
            if white[r][c]:
                j=c
                while j<C and white[r][j]: j+=1
                seg=[r*C+cc for cc in range(c,j)]; segs.append(seg)
                for q in seg: row_seg_of[q]=seg
                c=j
            else: c+=1
    for c in range(C):
        r=0
        while r<R:
            if white[r][c]:
                j=r
                while j<R and white[j][c]: j+=1
                seg=[rr*C+c for rr in range(r,j)]; segs.append(seg)
                for q in seg: col_seg_of[q]=seg
                r=j
            else: r+=1
    # lighters per white cell: union of its row segment and column segment
    # (a bulb lights exactly the white run in its row and column). Built from
    # the precomputed segments instead of ray-walking every cell.
    cells=[r*C+c for r in range(R) for c in range(C) if white[r][c]]
    # lighters per white cell: its row segment + column segment (self once).
    lighters=[None]*(R*C)
    for cell in cells:
        lighters[cell]=row_seg_of[cell]+[q for q in col_seg_of[cell] if q!=cell]
    # Index maps for the worklist propagate.
    cell_nums = {}
    for ni, (_d, nb) in enumerate(nums):
        for p in nb:
            cell_nums.setdefault(p, []).append(ni)
    seg_index = {}
    cell_segs = {}
    for si, seg in enumerate(segs):
        seg_index[id(seg)] = si
        for q in seg:
            cell_segs.setdefault(q, set()).add(si)
    cell_segs = {q: tuple(v) for q, v in cell_segs.items()}

    def propagate(state, lit=None, seed=None):
        # state: bytearray size R*C, 0=unknown, 1=bulb, 2=off (white cells only)
        # `lit` (if given) must already cover every bulb in state.
        # seed=None: full initial scan. Otherwise seed=(nums, segs, cells)
        # touched by the single bulb placed since the last fixpoint; touch()
        # cascades from there, so only affected constraints re-run.
        if lit is None:
            lit = bytearray(R * C)
            for cell in cells:
                if state[cell] == 1:
                    for q in lighters[cell]: lit[q] = 1
        else:
            lit = bytearray(lit)
        _lighters = lighters
        if seed is None:
            q_nums = list(range(len(nums))); q_segs = list(range(len(segs)))
            q_cells = list(cells)
        else:
            q_nums = list(seed[0]); q_segs = list(seed[1]); q_cells = list(seed[2])
        in_num = bytearray(len(nums)); in_seg = bytearray(len(segs))
        in_cell = bytearray(R * C)
        for i in q_nums: in_num[i] = 1
        for i in q_segs: in_seg[i] = 1
        for q in q_cells: in_cell[q] = 1

        def push_num(ni):
            if not in_num[ni]:
                in_num[ni] = 1; q_nums.append(ni)

        def push_seg(si):
            if not in_seg[si]:
                in_seg[si] = 1; q_segs.append(si)

        def push_cell(q):
            if not in_cell[q]:
                in_cell[q] = 1; q_cells.append(q)

        def touch(p, b=0):
            for ni in cell_nums.get(p, ()): push_num(ni)
            if b:
                for si in cell_segs.get(p, ()): push_seg(si)
            for q in _lighters[p]: push_cell(q)

        while q_nums or q_segs or q_cells:
            while q_nums:
                ni = q_nums.pop(); in_num[ni] = 0
                digit, nb = nums[ni]
                bulbs = 0; nunk = 0
                for p in nb:
                    v = state[p]
                    if v == 1: bulbs += 1
                    elif v == 0: nunk += 1
                if bulbs > digit or bulbs + nunk < digit: return None
                if nunk and (bulbs + nunk == digit or bulbs == digit):
                    val = 1 if bulbs + nunk == digit else 2
                    for p in nb:
                        if state[p] == 0:
                            state[p] = val
                            if val == 1:
                                for q in _lighters[p]: lit[q] = 1
                                touch(p, 1)
                            else: touch(p)
            while q_segs:
                si = q_segs.pop(); in_seg[si] = 0
                bulbs = 0
                for p in segs[si]:
                    if state[p] == 1: bulbs += 1
                if bulbs > 1: return None
                if bulbs:
                    for p in segs[si]:
                        if state[p] == 0:
                            state[p] = 2; touch(p)
            while q_cells:
                q = q_cells.pop(); in_cell[q] = 0
                if lit[q]: continue
                first = -1; second = False
                for p in _lighters[q]:
                    if state[p] == 0:
                        if first < 0: first = p
                        else: second = True; break
                if first < 0: return None
                if not second:
                    state[first] = 1
                    for q2 in _lighters[first]: lit[q2] = 1
                    touch(first, 1)
        return lit
    def search(state, lit=None, seed=None):
        lit = propagate(state, lit, seed)
        if lit is None: return None
        best = None; best_cand = None; best_len = 1<<30
        _lighters = lighters; _st = state
        best_l = -1
        for cell in cells:
            if not lit[cell] and _st[cell] != 1:
                cnt = 0
                for q in _lighters[cell]:
                    if _st[q] == 0:
                        cnt += 1
                        if cnt > best_len: break
                if cnt < best_len or (cnt == best_len and len(_lighters[cell]) > best_l):
                    best = cell; best_len = cnt; best_l = len(_lighters[cell])
                    if best_len <= 1: break
        if best is not None:
            best_cand = [q for q in _lighters[best] if _st[q] == 0]
        if best is None:
            return state
        for p in best_cand:
            ns = bytearray(state); ns[p] = 1
            nlit = bytearray(lit)
            for q in _lighters[p]: nlit[q] = 1
            res = search(ns, nlit, (cell_nums.get(p, ()), cell_segs.get(p, ()), _lighters[p]))
            if res is not None: return res
        return None
    sol = search(bytearray(R * C))
    out=[]
    for r in range(R):
        row=[]
        for c in range(C):
            if white[r][c]: row.append('*' if sol[r*C+c]==1 else '.')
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
