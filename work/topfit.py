# -*- coding: utf-8 -*-
"""Top-side occupancy + helper to grow a free square from a seed point."""
import occ, math
_O = None
def grid(clear=0.4):
    global _O
    _O = occ.build_occupancy(clear)
    return _O
def ok(o, res, x, y, s):
    nx, ny = len(o[0]), len(o)
    ix1, ix2 = int(math.floor(x/res)), int(math.ceil((x+s)/res))
    iy1, iy2 = int(math.floor(y/res)), int(math.ceil((y+s)/res))
    if ix1 < 0 or iy1 < 0 or ix2 >= nx or iy2 >= ny: return False
    for iy in range(iy1, iy2+1):
        row = o[iy]
        for ix in range(ix1, ix2+1):
            if row[ix]: return False
    return True
def grow(o, res, cx, cy, s0=6.0, s1=20.0, step=0.1):
    """Grow a centred square around (cx,cy) as big as possible."""
    best = None
    s = s1
    while s >= s0 - 1e-9:
        x, y = cx - s/2, cy - s/2
        if ok(o, res, x, y, s): best = (round(x, 2), round(y, 2), round(s, 2)); break
        s -= step
    return best
if __name__ == '__main__':
    o, res = grid(0.4)
    seeds = {
        'A(center-left big)': (36.5, 48.8), 'B(right-mid big)': (84.5, 18.8), 'C(bottom-left corner)': (8.0, 11.5),
        'D(bottom-mid strip west)': (23.0, 7.4), 'E(bottom-mid strip east)': (48.5, 8.2), 'F(mid-right pocket)': (67.5, 26.5),
        'G(right small)': (96.8, 65.0), 'H(between U5&U1 low)': (34.0, 36.0), 'I(top-left corner)': (3.0, 67.5),
    }
    for k, (cx, cy) in seeds.items():
        best = grow(o, res, cx, cy)
        print(k, best)
