# -*- coding: utf-8 -*-
"""New board design model: placement, pads, geometry checks, routing helpers, render."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = 39.3700787
BW, BH = 100.0, 70.0

pins = json.load(open(os.path.join(HERE, 'pins26.json'), encoding='utf-8'))['value']
live = json.load(open(os.path.join(HERE, 'backup26_pre_autotest.json'), encoding='utf-8'))['value']
oldc = {c['d']: c for c in live['comps']}
oldp = pins['comps']

def rot(x, y, deg):
    r = math.radians(deg); c, s = math.cos(r), math.sin(r)
    return (x*c - y*s, x*s + y*c)

# local pad definitions (dx, dy, shape dict)
def local_from_old(d):
    c = oldc[d]; ox, oy, orot = c['x'], c['y'], c['rot'] or 0
    out = []
    for p in oldp[d]:
        dx, dy = rot(p['x']-ox, p['y']-oy, -orot)
        pd = list(p['pad'])
        if pd[0] in ('ELLIPSE', 'OVAL') and pd[1] < 20:
            pd[1] = round(pd[1]*M, 1)
        out.append({'n': p['n'], 'net': p['net'], 'dx': round(dx, 4), 'dy': round(dy, 4), 'pad': pd, 'hole': p.get('hole'), 'L': p['L']})
    return out

LOCAL = {d: local_from_old(d) for d in oldc}
# replaced components
def cap0805_local(nets):
    return [{'n': '1', 'net': nets[0], 'dx': -1.001, 'dy': 0.0, 'pad': ['RECT', 55.5, 53.1, 0], 'hole': 0, 'L': 1},
            {'n': '2', 'net': nets[1], 'dx': 1.001, 'dy': 0.0, 'pad': ['RECT', 55.5, 53.1, 0], 'hole': 0, 'L': 1}]
CAPS0805 = ['C1', 'C2', 'C3', 'C4', 'C5', 'C8', 'C18', 'C19', 'C20', 'C21', 'C23', 'C24', 'C26']
for d in CAPS0805:
    nets = [p['net'] for p in sorted(oldp[d], key=lambda p: p['n'])]
    LOCAL[d] = cap0805_local(nets)
LOCAL['U4'] = [{'n': str(i+1), 'net': ['GND', '+3V3', 'SCL', 'SDA'][i], 'dx': round(-3.81 + i*2.54, 3), 'dy': 0.0,
                'pad': ['RECT', 66.9, 66.9, 0] if i == 0 else ['ELLIPSE', 66.9, 66.9], 'hole': 1.0, 'L': 12} for i in range(4)]

# body bounding boxes half extents (hx, hy) relative to origin (approx, for clearance/render)
BODY = {
 'C1': (1.7, 0.9), 'C2': (1.7, 0.9), 'C6': (1.7, 0.9), 'C7': (1.7, 0.9),
 'C22': (2.1, 2.1), 'C25': (2.1, 2.1), 'D1': (2.8, 1.5), 'D2': (2.6, 2.6),
 'J1': (1.5, 2.6), 'J3': (5.0, 5.0), 'R1': (1.7, 0.9), 'R10': (1.7, 0.9), 'R2': (1.7, 0.9), 'R3': (1.7, 0.9),
 'R4': (1.7, 0.9), 'R5': (1.7, 0.9), 'R6': (1.7, 0.9), 'R7': (1.7, 0.9), 'R8': (1.7, 0.9), 'R9': (1.7, 0.9),
 'SW1': (7.5, 5.25), 'SW2': (6.3, 6.3), 'SW3': (3.2, 3.2), 'U1': (11.25, 9.3), 'U2': (5.6, 5.6),
 'U4': (5.3, 1.3), 'U5': (12.0, 7.6), 'U6': (11.5, 8.2), 'U7': (9.8, 4.2), 'U3': (10.5, 9.0),
}
for d in CAPS0805: BODY[d] = (1.7, 0.9)

# ---------- NEW PLACEMENT ----------
POS = {
 # power (left)
 'J1': (6.35, 38.10, 0), 'D1': (20.40, 37.30, 0), 'SW1': (6.35, 25.40, 90), 'C25': (14.22, 31.75, 0),
 'U6': (25.5, 19.0, 180), 'C6': (20.0, 28.7, 0), 'C7': (39.5, 27.6, 0), 'C22': (48.5, 29.0, 0),
 # middle
 'U1': (56.0, 49.0, 0), 'U4': (38.5, 64.2, 0), 'C26': (35.8, 61.2, 0),
 'R1': (69.4, 56.0, 0), 'R2': (69.4, 53.4, 0), 'C3': (69.4, 50.8, 0), 'R3': (69.4, 48.2, 0), 'C4': (69.4, 45.6, 0),
 'SW2': (45.3, 10.67, 0), 'SW3': (58.0, 17.0, 0),
 'R4': (57.0, 9.8, 0), 'C18': (57.0, 4.6, 180), 'R5': (63.5, 9.8, 0), 'C19': (63.5, 4.6, 180),
 'R6': (70.0, 9.8, 0), 'C20': (70.0, 4.6, 180),
 'R7': (38.5, 36.0, 0), 'R8': (38.5, 33.2, 180), 'C21': (39.5, 30.4, 0),
 # audio / right
 'C1': (89.3, 35.9, 0), 'C2': (89.3, 38.9, 0), 'R9': (96.3, 14.5, 0), 'R10': (96.3, 18.0, 0),
 'U2': (80.01, 38.10, 0), 'J3': (94.0, 45.0, 0), 'D2': (90.5, 59.5, 180),
 'U7': (76.5, 64.0, 0), 'C23': (63.6, 67.2, 180), 'C24': (91.2, 54.6, 180),
 'C5': (85.5, 4.6, 0), 'C8': (80.5, 4.6, 0),
 'U5': (16.51, 48.26, 0),
 # changed-value stays: C1/C2 0402 1uF, others
}
U3C = (83.13, 17.78)
# bare pads of U3 (keep old geometry); J2 deleted
U3_PADS = [dict(p) for p in pins['orphans'] if not (60 < p['x'] < 71 and 32 < p['y'] < 36)]

def build_pads(pos=None):
    pos = pos or POS
    pads = []
    for d, (x, y, r) in pos.items():
        for lp in LOCAL[d]:
            dx, dy = rot(lp['dx'], lp['dy'], r)
            w, h = lp['pad'][1], lp['pad'][2]
            if d == 'SW1': w, h = 196.9, 63.0
            pads.append({'comp': d, 'n': lp['n'], 'net': lp['net'], 'x': round(x+dx, 3), 'y': round(y+dy, 3),
                         'shape': lp['pad'][0], 'w': w, 'h': h, 'hole': lp['hole'], 'L': lp['L']})
    for p in U3_PADS:
        pads.append({'comp': 'U3', 'n': p['n'], 'net': p['net'], 'x': p['x'], 'y': p['y'], 'shape': 'RECT',
                     'w': 63.0, 'h': 63.0, 'hole': 1.0, 'L': 12})
    return pads

def pad_wh(p):
    # pad dims in mm (raw stored in mil)
    return p['w']/M, p['h']/M

def pad_r(p):
    w, h = pad_wh(p)
    return max(w, h)/2

def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx-ax, by-ay
    if dx == 0 and dy == 0: return math.hypot(px-ax, py-ay)
    t = max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

def check_placement(pos=None):
    pos = pos or POS
    pads = build_pads(pos)
    issues = []
    # body vs body
    names = list(pos.keys())
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            a, b = names[i], names[j]
            ax, ay, ar = pos[a]; bx, by, br = pos[b]
            ah = BODY[a]; bh = BODY[b]
            if ar in (90, 270): ah = (ah[1], ah[0])
            if br in (90, 270): bh = (bh[1], bh[0])
            ox = (ah[0]+bh[0]) - abs(ax-bx); oy = (ah[1]+bh[1]) - abs(ay-by)
            if ox > 0.15 and oy > 0.15:
                issues.append('BODY %s~%s overlap x%.2f y%.2f' % (a, b, ox, oy))
    # pad vs pad diff net
    for i in range(len(pads)):
        for j in range(i+1, len(pads)):
            p, q = pads[i], pads[j]
            if p['net'] == q['net'] and p['net']: continue
            if p['comp'] == q['comp']: continue
            r1 = pad_r(p); r2 = pad_r(q)
            gap = math.hypot(p['x']-q['x'], p['y']-q['y']) - r1 - r2
            if gap < 0.2:
                issues.append('PAD %s.%s(%s) ~ %s.%s(%s) gap %.2f @(%.1f,%.1f)' % (p['comp'], p['n'], p['net'], q['comp'], q['n'], q['net'], gap, p['x'], p['y']))
    # pads inside board
    for p in pads:
        if not (1.0 <= p['x'] <= BW-1.0 and 1.0 <= p['y'] <= BH-1.0):
            issues.append('EDGE %s.%s (%.2f,%.2f)' % (p['comp'], p['n'], p['x'], p['y']))
    return pads, issues

if __name__ == '__main__':
    pads, issues = check_placement()
    print('pads', len(pads), 'issues', len(issues))
    for s in issues: print(' ', s)

# ---------- RENDER ----------
def render(path='place26.png', pos=None, routes=None, texts=None, scale=10, show_net=False):
    from PIL import Image, ImageDraw, ImageFont
    pos = pos or POS
    pads = build_pads(pos)
    W, H = int(BW*scale), int(BH*scale)
    im = Image.new('RGB', (W, H), (18, 22, 30)); dr = ImageDraw.Draw(im)
    def px(x, y): return (x*scale, (BH-y)*scale)
    # board
    dr.rectangle([px(0, BH), px(BW, 0)], outline=(120, 140, 160), width=2)
    for g in range(0, 101, 10):
        dr.line([px(g, 0), px(g, BH)], fill=(30, 36, 48)); dr.text((g*scale+2, H-12), str(g), fill=(90, 100, 115))
    for g in range(0, 71, 10):
        dr.line([px(0, g), px(BW, g)], fill=(30, 36, 48)); dr.text((2, (BH-g)*scale-11), str(g), fill=(90, 100, 115))
    # bodies
    for d, (x, y, r) in pos.items():
        hx, hy = BODY[d]
        if r in (90, 270): hx, hy = hy, hx
        dr.rectangle([px(x-hx, y+hy), px(x+hx, y-hy)], outline=(70, 150, 110), width=1)
        dr.text((px(x, y)[0]-len(d)*3, px(x, y)[1]-5), d, fill=(130, 220, 170))
    if routes:
        for rt in routes:
            col = (200, 80, 70) if rt.get('L', 1) == 1 else (70, 110, 220)
            pts = [px(x, y) for x, y in rt['pts']]
            dr.line(pts, fill=col, width=max(1, int(round(rt.get('w', 0.3)*scale))))
    for p in pads:
        r = max(1, int(round(pad_r(p)*scale)))
        c = px(p['x'], p['y'])
        if p['net'] == 'GND': col = (60, 70, 85)
        elif p['net'] == '+5V': col = (230, 90, 60)
        elif p['net'] == '+3V3': col = (230, 180, 60)
        else:
            import hashlib
            h = hashlib.md5((p['net'] or p['comp']).encode()).digest()
            col = (90 + h[0] % 140, 110 + h[1] % 130, 120 + h[2] % 120)
        dr.ellipse([c[0]-r, c[1]-r, c[0]+r, c[1]+r], fill=col, outline=(0, 0, 0))
    if texts:
        for t in texts:
            x, y, s, fs = t['x'], t['y'], t['t'], t.get('fs', 0.8)
            dr.text((x*scale, (BH-y)*scale), s, fill=(230, 220, 150))
    im.save(path)
    return path
