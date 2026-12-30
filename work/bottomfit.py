# -*- coding: utf-8 -*-
"""Bottom-side obstacle grid + 4x3 gallery fit search."""
import json, math, b26
LIVE = json.load(open('live_s19.json', encoding='utf-8'))['value']
W, H, res = 100.0, 70.0, 0.1
nx, ny = int(W/res), int(H/res)
occ = [[False]*nx for _ in range(ny)]

def rect(cx, cy, hx, hy):
    for iy in range(max(0, int((cy-hy)/res)), min(ny, int((cy+hy)/res)+1)):
        for ix in range(max(0, int((cx-hx)/res)), min(nx, int((cx+hx)/res)+1)):
            occ[iy][ix] = True
def circ(cx, cy, r):
    for iy in range(max(0, int((cy-r)/res)), min(ny, int((cy+r)/res)+1)):
        for ix in range(max(0, int((cx-r)/res)), min(nx, int((cx+r)/res)+1)):
            if (ix+0.5)*res-cx or True:
                if math.hypot((ix+0.5)*res-cx, (iy+0.5)*res-cy) <= r: occ[iy][ix] = True
CL = 0.35
for p in LIVE['pads']:
    if p['L'] != 12: continue
    pd = p['pad']; sh = pd[0]
    w, h = pd[1]/b26.M, pd[2]/b26.M
    if max(w, h) < 0.3: w = h = 1.6
    if sh == 'RECT':
        rect(p['x'], p['y'], w/2+CL, h/2+CL)
    else:
        # through-hole oval pads: use max dimension as circle-safe + capsule along longer axis
        rr = min(w, h)/2 + CL
        if min(w, h) < 0.3: rr = max(w, h)/2 + CL
        half = max(0.0, max(w, h)/2 - max(rr-CL, 0.05))
        n = 40
        for t in range(n+1):
            s = -half + 2*half*t/n
            circ(p['x'] + (s if w >= h else 0), p['y'] + (s if h > w else 0), rr)
for v in LIVE['vias']:
    r = max(0.6, v['d'])/2 + 0.45
    circ(v['x'], v['y'], r)
# board margin & rounded corners
m = 1.6
for iy in range(ny):
    for ix in range(nx):
        x, y = (ix+0.5)*res, (iy+0.5)*res
        if x < m or x > W-m or y < m or y > H-m: occ[iy][ix] = True; continue
        cx = 3.0 if x < 3 else (W-3 if x > W-3 else None)
        cy = 3.0 if y < 3 else (H-3 if y > H-3 else None)
        if cx is not None and cy is not None and math.hypot(x-cx, y-cy) > 3-m: occ[iy][ix] = True

def box_free(x1, y1, x2, y2):
    ix1, ix2 = int(x1/res), int(x2/res)
    iy1, iy2 = int(y1/res), int(y2/res)
    if ix1 < 0 or iy1 < 0 or ix2 >= nx or iy2 >= ny: return False
    for iy in range(iy1, iy2+1):
        row = occ[iy]
        for ix in range(ix1, ix2+1):
            if row[ix]: return False
    return True

if __name__ == '__main__':
    print('bottom free %.3f' % (sum(not c for r in occ for c in r)/(nx*ny)))
    # 4 cols x 3 rows gallery search
    best = None
    s = 22.0
    while s >= 14.0:
        g = round(s*0.08, 2)
        tw, th = 4*s + 3*g, 3*s + 2*g
        found = []
        x0 = m
        while x0 + tw <= W - m + 1e-6:
            y0 = m
            while y0 + th <= H - m + 1e-6:
                ok = True
                for r in range(3):
                    for c in range(4):
                        xa = x0 + c*(s+g); ya = y0 + r*(s+g)
                        if not box_free(xa, ya, xa+s-0.02, ya+s-0.02): ok = False; break
                    if not ok: break
                if ok: found.append((round(x0,2), round(y0,2)))
                y0 += 0.25
            x0 += 0.25
        if found:
            print('s=%.1f g=%.2f total %.1fx%.1f solutions=%d sample=%s' % (s, g, tw, th, len(found), found[:6]))
            if best is None: best = (s, g, found)
        s -= 0.5
    if best:
        s, g, found = best
        # pick the most centered solution
        tw, th = 4*s+3*g, 3*s+2*g
        cx, cy = (W-tw)/2, (H-th)/2
        f = min(found, key=lambda p: (p[0]-cx)**2 + (p[1]-cy)**2)
        print('BEST s=%.1f gutter=%.2f x0=%.2f y0=%.2f (ideal centered %.2f,%.2f)' % (s, g, f[0], f[1], cx, cy))
