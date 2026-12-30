# -*- coding: utf-8 -*-
"""Top-side occupancy map for placement of colour-silkscreen artwork (mm space)."""
import json, math, sys
import b26, silk26
from PIL import Image, ImageDraw

LIVE = json.load(open('live_s19.json', encoding='utf-8'))['value']
BW, BH, R = 100.0, 70.0, 3.0
SC = 12  # px / mm

def body_rect(d):
    x, y, r = b26.POS[d]
    hx, hy = b26.BODY[d]
    if r in (90, 270): hx, hy = hy, hx
    return (x-hx, y-hy, x+hx, y+hy)

def strings():
    out = []
    for s in silk26.S:
        w = silk26.width(s['t'], s['fs'])
        if s.get('rot', 0) == 90:
            box = (s['x'], s['y'], s['x'] + s['fs'], s['y'] + w)
        else:
            box = (s['x'], s['y'], s['x'] + w, s['y'] + s['fs'] * 1.15)
        out.append((box, s['t']))
    for d, (x, y) in silk26.DES.items():
        w = max(0.62 * 0.7 * len(d), 0.5)
        out.append(((x - w/2, y, x + w/2, y + 0.8), d))
    return out

def pads():
    out = []
    for p in LIVE['pads']:
        pd = p['pad']; sh = pd[0]
        if sh == 'RECT':
            w, h = pd[1]/b26.M, pd[2]/b26.M
            rot = pd[3] if len(pd) > 3 else 0
            if p.get('rot'): rot = p['rot']
            out.append(((p['x'], p['y']), sh, w, h, math.radians(rot or 0)))
        else:
            w, h = pd[1]/b26.M, pd[2]/b26.M
            out.append(((p['x'], p['y']), sh, w, h, 0.0))
    return out

def vias():
    return [((v['x'], v['y']), v['d'] if v['d'] > 0.01 else 0.6) for v in LIVE['vias']]

def dist_rect(px, py, cx, cy, w, h, ang):
    dx, dy = px-cx, py-cy
    c, s = math.cos(-ang), math.sin(-ang)
    lx, ly = dx*c - dy*s, dx*s + dy*c
    qx, qy = abs(lx) - w/2, abs(ly) - h/2
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0)

def build_occupancy(clear=0.6):
    """Return set of grid cells (0.25 mm) occupied by pads / bodies / silk / vias, dilated by clear."""
    res = 0.25
    nx, ny = int(BW/res), int(BH/res)
    occ = [[False]*nx for _ in range(ny)]
    def mark_pt(x, y):
        ix, iy = int(x/res), int(y/res)
        if 0 <= ix < nx and 0 <= iy < ny: occ[iy][ix] = True
    # board edge margin
    m = clear
    for iy in range(ny):
        for ix in range(nx):
            x, y = (ix+0.5)*res, (iy+0.5)*res
            if x < m or x > BW-m or y < m or y > BH-m:
                occ[iy][ix] = True; continue
            # rounded corners (R=3): corner centres at (R,R) etc.
            cx = R if x < R else (BW-R if x > BW-R else None)
            cy = R if y < R else (BH-R if y > BH-R else None)
            if cx is not None and cy is not None:
                if math.hypot(x-cx, y-cy) > R - m: occ[iy][ix] = True
    # bodies
    for d in b26.POS:
        x1, y1, x2, y2 = body_rect(d)
        for iy in range(max(0, int((y1-clear)/res)), min(ny, int((y2+clear)/res)+1)):
            for ix in range(max(0, int((x1-clear)/res)), min(nx, int((x2+clear)/res)+1)):
                if (x1-clear) <= (ix+0.5)*res <= (x2+clear) and (y1-clear) <= (iy+0.5)*res <= (y2+clear):
                    occ[iy][ix] = True
    # pads (shape aware, dilated by clear)
    for (cx, cy), sh, w, h, ang in pads():
        ex = max(w, h)/2 + clear
        for iy in range(max(0, int((cy-ex)/res)), min(ny, int((cy+ex)/res)+1)):
            for ix in range(max(0, int((cx-ex)/res)), min(nx, int((cx+ex)/res)+1)):
                x, y = (ix+0.5)*res, (iy+0.5)*res
                if sh == 'RECT':
                    dd = dist_rect(x, y, cx, cy, w, h, ang)
                    if dd <= clear: occ[iy][ix] = True
                else:
                    dx, dy = x-cx, y-cy
                    if sh == 'ELLIPSE':
                        if (dx/(w/2+clear))**2 + (dy/(h/2+clear))**2 <= 1: occ[iy][ix] = True
                    else:  # OVAL / capsule
                        if w >= h:
                            r = h/2; half = max(0.0, w/2 - r)
                            if math.hypot(max(abs(dx)-half, 0), dy) <= r + clear: occ[iy][ix] = True
                        else:
                            r = w/2; half = max(0.0, h/2 - r)
                            if math.hypot(dx, max(abs(dy)-half, 0)) <= r + clear: occ[iy][ix] = True
    # vias / drills
    for (cx, cy), d in vias():
        rr = d/2 + clear
        for iy in range(max(0, int((cy-rr)/res)), min(ny, int((cy+rr)/res)+1)):
            for ix in range(max(0, int((cx-rr)/res)), min(nx, int((cx+rr)/res)+1)):
                if math.hypot((ix+0.5)*res-cx, (iy+0.5)*res-cy) <= rr: occ[iy][ix] = True
    # strings
    for (x1, y1, x2, y2), txt in strings():
        for iy in range(max(0, int((y1-clear)/res)), min(ny, int((y2+clear)/res)+1)):
            for ix in range(max(0, int((x1-clear)/res)), min(nx, int((x2+clear)/res)+1)):
                occ[iy][ix] = True
    return occ, res

def render(occ, res, path, extra=None):
    nx, ny = len(occ[0]), len(occ)
    im = Image.new('RGB', (int(BW*4), int(BH*4)), (18, 18, 22))
    dr = ImageDraw.Draw(im, 'RGBA')
    for iy in range(ny):
        for ix in range(nx):
            if not occ[iy][ix]:
                dr.rectangle([ix*res*4, (BH-(iy+1)*res)*4, (ix+1)*res*4, (BH-iy*res)*4], fill=(40, 90, 70, 255))
    # smooth: draw occupied-free as unified green; then overlay parts
    for d in b26.POS:
        x1, y1, x2, y2 = body_rect(d)
        dr.rectangle([x1*4, (BH-y2)*4, x2*4, (BH-y1)*4], outline=(255, 200, 0, 255), fill=(120, 100, 30, 120))
        dr.text((x1*4+3, (BH-y2)*4+2), d, fill=(255, 255, 180, 255))
    for (cx, cy), sh, w, h, ang in pads():
        dr.ellipse([(cx-w/2)*4, (BH-cy-h/2)*4, (cx+w/2)*4, (BH-cy+h/2)*4], fill=(200, 40, 40, 180))
    for (cx, cy), d in vias():
        dr.ellipse([(cx-0.4)*4, (BH-cy-0.4)*4, (cx+0.4)*4, (BH-cy+0.4)*4], fill=(220, 220, 220, 220))
    for (x1, y1, x2, y2), txt in strings():
        dr.rectangle([x1*4, (BH-y2)*4, x2*4, (BH-y1)*4], fill=(70, 130, 255, 110))
    # grid every 5mm
    for g in range(0, 101, 5):
        dr.line([g*4, 0, g*4, BH*4], fill=(255, 255, 255, 28))
        dr.text((g*4+2, 2), str(g), fill=(200, 200, 200, 200))
    for g in range(0, 71, 5):
        dr.line([0, (BH-g)*4, BW*4, (BH-g)*4], fill=(255, 255, 255, 28))
        dr.text((2, (BH-g)*4+2), str(g), fill=(200, 200, 200, 200))
    if extra:
        for (x, y, w, h, col) in extra:
            dr.rectangle([x*4, (BH-y-h)*4, (x+w)*4, (BH-y)*4], outline=col, width=2)
    im.save(path)

if __name__ == '__main__':
    occ, res = build_occupancy(0.6)
    render(occ, res, 'occ_map.png')
    print('free ratio %.3f' % (sum(not c for r in occ for c in r)/(len(occ)*len(occ[0]))))
