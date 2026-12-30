# -*- coding: utf-8 -*-
"""Search a justified 4x3 gallery on the bottom side (columns/rows may have individual offsets)."""
import bottomfit as B
occ = B.occ; res = B.res; ny = len(occ); nx = len(occ[0])
I = [[0]*(nx+1) for _ in range(ny+1)]
for y in range(ny):
    ra = 0; cur = I[y]; nxt = I[y+1]; orow = occ[y]
    for x in range(nx):
        ra += orow[x]; nxt[x+1] = cur[x+1] + ra
def free(x1, y1, x2, y2):
    ix1, iy1, ix2, iy2 = int(round(x1/res)), int(round(y1/res)), int(round(x2/res)), int(round(y2/res))
    if ix1 < 0 or iy1 < 0 or ix2 >= nx or iy2 >= ny: return False
    return (I[iy2+1][ix2+1]-I[iy1][ix2+1]-I[iy2+1][ix1]+I[iy1][ix1]) == 0

def cols_ok(s, rows, xs, gap):
    # given row y list, return set of x (in 0.25 grid) where cell free in all rows
    out = []
    for xi in xs:
        ok = True
        for y in rows:
            if not free(xi, y, xi+s-0.02, y+s-0.02): ok = False; break
        if ok: out.append(xi)
    return out

def search(s, cols=4, rows=3, gap=1.4, margin=2.0, xstep=0.25, ystep=0.5):
    xs = [round(margin + i*xstep, 4) for i in range(int((100-margin-s)/xstep)+1)]
    ys = [round(margin + i*ystep, 4) for i in range(int((70-margin-s)/ystep)+1)]
    # precompute per y row, bitmask of x positions free for a cell
    nyv = len(ys); nxv = len(xs)
    rowmask = []
    for y in ys:
        m = 0
        for i, x in enumerate(xs):
            if free(x, y, x+s-0.02, y+s-0.02): m |= (1 << i)
        rowmask.append(m)
    # allowed start-position bitset for 4 columns with gap: for a given mask of free x, need 4 set bits spaced >= gap
    need = int(round((s+gap)/xstep))
    def pick(mask):
        res = []
        def rec(start, chosen):
            if len(chosen) == cols:
                res.append(tuple(chosen)); return
            for i in range(start, nxv):
                if (mask >> i) & 1:
                    chosen.append(i)
                    rec(i + need, chosen)
                    chosen.pop()
                    if len(res) > 0: pass
        # limit
        out = []
        def rec2(start, chosen):
            if out: return
            if len(chosen) == cols: out.append(tuple(chosen)); return
            maxi = nxv - (cols - len(chosen)) * 1
            for i in range(start, nxv):
                if (mask >> i) & 1 and (len(chosen) == cols - 1 or i + need*(cols-1-len(chosen)) < nxv):
                    chosen.append(i); rec2(i + need, chosen); chosen.pop()
                    if out: return
        rec2(0, [])
        return out[0] if out else None
    # choose row triples with gap >= gap (0.5 step -> need step count)
    yneed = int(round((s+gap)/ystep))
    best = None
    for r1 in range(0, nyv):
        for r2 in range(r1+yneed, nyv):
            for r3 in range(r2+yneed, nyv):
                m = rowmask[r1] & rowmask[r2] & rowmask[r3]
                if bin(m).count('1') < cols: continue
                pickx = pick(m)
                if pickx:
                    xr = [xs[i] for i in pickx]; yr = [ys[r1], ys[r2], ys[r3]]
                    return dict(s=s, xs=xr, ys=yr, gap=gap)
    return None

if __name__ == '__main__':
    s = 21.0
    while s >= 12.0:
        r = search(s, 4, 3, gap=round(s*0.09, 2))
        if r:
            print('FOUND', r); break
        print('no fit s=%.2f' % s)
        s -= 0.25
