# -*- coding: utf-8 -*-
"""Routing geometry model + checker + renderer for new layout."""
import math, json, os
import b26

CLR = 0.25          # track/track, track/pad, via clearance target
CLR_VIA = 0.22
EDGE = 0.4

# ---------------- geometry primitives ----------------
def seg_pt_dist(a, b, p):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx-ax, by-ay
    L2 = dx*dx+dy*dy
    if L2 == 0: return math.hypot(px-ax, py-ay)
    t = max(0.0, min(1.0, ((px-ax)*dx+(py-ay)*dy)/L2))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

def _ccw(a, b, c): return (c[1]-a[1])*(b[0]-a[0]) - (b[1]-a[1])*(c[0]-a[0])

def seg_intersect(a, b, c, d):
    def o(p, q, r):
        v = (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
        return 0 if abs(v) < 1e-12 else (1 if v > 0 else 2)
    o1, o2, o3, o4 = o(a, b, c), o(a, b, d), o(c, d, a), o(c, d, b)
    if o1 != o2 and o3 != o4: return True
    def on(p, q, r):
        return min(p[0], q[0])-1e-12 <= r[0] <= max(p[0], q[0])+1e-12 and min(p[1], q[1])-1e-12 <= r[1] <= max(p[1], q[1])+1e-12
    return (o1 == 0 and on(a, b, c)) or (o2 == 0 and on(a, b, d)) or (o3 == 0 and on(c, d, a)) or (o4 == 0 and on(c, d, b))

def seg_seg_dist(a, b, c, d):
    if seg_intersect(a, b, c, d): return 0.0
    return min(seg_pt_dist(a, b, c), seg_pt_dist(a, b, d), seg_pt_dist(c, d, a), seg_pt_dist(c, d, b))

def pt_rect_dist(x, y, rx, ry, rw, rh):
    dx = max(rx-rw/2 - x, 0.0, x - (rx+rw/2))
    dy = max(ry-rh/2 - y, 0.0, y - (ry+rh/2))
    return math.hypot(dx, dy)

def seg_rect_dist(a, b, rx, ry, rw, rh):
    # 0 if segment touches rect
    x0, x1, y0, y1 = rx-rw/2, rx+rw/2, ry-rh/2, ry+rh/2
    for p in (a, b):
        if x0-1e-12 <= p[0] <= x1+1e-12 and y0-1e-12 <= p[1] <= y1+1e-12: return 0.0
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # if one point is inside handled; check segment crossing rect edges
    for i in range(4):
        c, d = corners[i], corners[(i+1) % 4]
        if seg_intersect(a, b, c, d): return 0.0
    return min(min(seg_pt_dist(a, b, c) for c in corners),
               min(pt_rect_dist(p[0], p[1], rx, ry, rw, rh) for p in (a, b)))

def segs(rt):
    pts = rt['pts']; out = []
    for i in range(len(pts)-1):
        if math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) > 1e-9:
            out.append((pts[i], pts[i+1], rt['w'], rt['net'], rt['L'], rt.get('name', '')))
    return out

def all_segs(routes):
    out = []
    for rt in routes: out.extend(segs(rt))
    return out

# ---------------- checker ----------------
def check(routes, vias, pads=None, verbose=True, conn=True):
    if pads is None:
        pads, _ = b26.check_placement()
    P = []
    for p in pads:
        w, h = b26.pad_wh(p)
        P.append(dict(p, w=w, h=h))
    S = all_segs(routes)
    V = []
    for v in vias:
        V.append(dict(v, r=v.get('d', 0.6)/2))

    errs = []
    for (a, b, w, net, L, nm) in S:
        for p in P:
            if p['net'] == net: continue
            if p['L'] != 12 and p['L'] != L: continue
            d = seg_rect_dist(a, b, p['x'], p['y'], p['w'], p['h'])
            gap = d - w/2
            if gap < CLR - 1e-9:
                errs.append('TRK-PAD gap %.2f %s w%.2f L%d (%.2f,%.2f)-(%.2f,%.2f) ~ %s.%s(%s)@(%.2f,%.2f)' % (gap, net, w, L, a[0], a[1], b[0], b[1], p['comp'], p['n'], p['net'], p['x'], p['y']))
        # edge
        for (x, y) in (a, b):
            if x - w/2 < EDGE - 1e-9 or x + w/2 > b26.BW-EDGE+1e-9 or y - w/2 < EDGE-1e-9 or y + w/2 > b26.BH-EDGE+1e-9:
                errs.append('TRK-EDGE %s w%.2f L%d (%.2f,%.2f)-(%.2f,%.2f)' % (net, w, L, a[0], a[1], b[0], b[1])); break
    # Tracks vs tracks
    for i in range(len(S)):
        a, b, w1, n1, L1, _ = S[i]
        for j in range(i+1, len(S)):
            c, d, w2, n2, L2, _ = S[j]
            if L1 != L2 or n1 == n2: continue
            gap = seg_seg_dist(a, b, c, d) - (w1+w2)/2
            if gap < CLR - 1e-9:
                errs.append('TRK-TRK gap %.2f %s(w%.2f) L%d (%.2f,%.2f)-(%.2f,%.2f) ~ %s(w%.2f) (%.2f,%.2f)-(%.2f,%.2f)' % (gap, n1, w1, L1, a[0], a[1], b[0], b[1], n2, w2, c[0], c[1], d[0], d[1]))
    # Vias
    for v in V:
        vx, vy, r, net = v['x'], v['y'], v['r'], v['net']
        if vx-r < EDGE-1e-9 or vx+r > b26.BW-EDGE+1e-9 or vy-r < EDGE-1e-9 or vy+r > b26.BH-EDGE+1e-9:
            errs.append('VIA-EDGE %s (%.2f,%.2f)' % (net, vx, vy))
        for p in P:
            if p['net'] == net:
                # via-in-SMD-pad warning
                if p['L'] == 1 and pt_rect_dist(vx, vy, p['x'], p['y'], p['w'], p['h']) < 0.05 and not v.get('inpad'):
                    errs.append('VIA-IN-PAD %s (%.2f,%.2f) in %s.%s' % (net, vx, vy, p['comp'], p['n']))
                continue
            gap = pt_rect_dist(vx, vy, p['x'], p['y'], p['w'], p['h']) - r
            if gap < CLR_VIA - 1e-9:
                errs.append('VIA-PAD gap %.2f %s (%.2f,%.2f) ~ %s.%s(%s)@(%.2f,%.2f)' % (gap, net, vx, vy, p['comp'], p['n'], p['net'], p['x'], p['y']))
        for (a, b, w, n2, L2, _l) in S:
            if n2 == net: continue
            gap = seg_pt_dist(a, b, (vx, vy)) - w/2 - r
            if gap < CLR_VIA - 1e-9:
                errs.append('VIA-TRK gap %.2f %s (%.2f,%.2f) ~ %s w%.2f (%.2f,%.2f)-(%.2f,%.2f)' % (gap, net, vx, vy, n2, w, a[0], a[1], b[0], b[1]))
    for i in range(len(V)):
        for j in range(i+1, len(V)):
            if V[i]['net'] == V[j]['net']: continue
            gap = math.hypot(V[i]['x']-V[j]['x'], V[i]['y']-V[j]['y']) - V[i]['r'] - V[j]['r']
            if gap < CLR_VIA - 1e-9:
                errs.append('VIA-VIA gap %.2f %s(%.2f,%.2f) ~ %s(%.2f,%.2f)' % (gap, V[i]['net'], V[i]['x'], V[i]['y'], V[j]['net'], V[j]['x'], V[j]['y']))

    # connectivity
    misses = []
    if conn:
        from collections import defaultdict
        netpads = defaultdict(list)
        for p in P:
            if p['net']: netpads[p['net']].append(p)
        nodes = []  # (type, obj)
        for p in P: nodes.append(('pad', p))
        for s in S: nodes.append(('seg', s))
        for v in V: nodes.append(('via', v))
        par = list(range(len(nodes)))
        def find(i):
            while par[i] != i:
                par[i] = par[par[i]]; i = par[i]
            return i
        def union(i, j):
            a, b = find(i), find(j)
            if a != b: par[a] = b
        def pl(p, L):
            if p['L'] == 12: return True
            return p['L'] == L
        idx_pad = {}; idx_seg = {}; idx_via = {}
        for i, (t, o) in enumerate(nodes):
            if t == 'pad': idx_pad[id(o)] = i
            elif t == 'seg': idx_seg[id(o)] = i
            else: idx_via[id(o)] = i
        for i in range(len(nodes)):
            t1, o1 = nodes[i]
            for j in range(i+1, len(nodes)):
                t2, o2 = nodes[j]
                if t1 == 'pad' and t2 == 'pad':
                    continue
                if t1 == 'seg' and t2 == 'pad' or t1 == 'pad' and t2 == 'seg':
                    sgo, pd = (o1, o2) if t1 == 'seg' else (o2, o1)
                    a, b, w1, n1, L1, _ = sgo
                    if pd['net'] != n1 or not pl(pd, L1): continue
                    if seg_rect_dist(a, b, pd['x'], pd['y'], pd['w'], pd['h']) <= w1/2 + 0.02: union(i, j)
                elif t1 == 'seg' and t2 == 'seg':
                    a, b, w1, n1, L1, _ = o1; c, d, w2, n2, L2, _ = o2
                    if n1 != n2 or L1 != L2: continue
                    if seg_seg_dist(a, b, c, d) <= (w1+w2)/2 + 0.02: union(i, j)
                elif t1 == 'seg' and t2 == 'via' or t1 == 'via' and t2 == 'seg':
                    sgo, vv = (o1, o2) if t1 == 'seg' else (o2, o1)
                    a, b, w1, n1, L1, _ = sgo
                    if vv['net'] != n1: continue
                    if seg_pt_dist(a, b, (vv['x'], vv['y'])) <= w1/2 + vv['r'] + 0.02: union(i, j)
                elif t1 == 'pad' and t2 == 'via' or t1 == 'via' and t2 == 'pad':
                    pd, vv = (o1, o2) if t1 == 'pad' else (o2, o1)
                    if pd['net'] != vv['net']: continue
                    if pt_rect_dist(vv['x'], vv['y'], pd['x'], pd['y'], pd['w'], pd['h']) <= vv['r'] + 0.02: union(i, j)
                elif t1 == 'via' and t2 == 'via':
                    if o1['net'] != o2['net']: continue
                    if math.hypot(o1['x']-o2['x'], o1['y']-o2['y']) <= o1['r'] + o2['r'] + 0.02: union(i, j)
        for net, ps in sorted(netpads.items()):
            if net == 'GND': continue
            if len(ps) < 2: continue
            roots = set(find(idx_pad[id(p)]) for p in ps)
            if len(roots) > 1:
                groups = defaultdict(list)
                for p in ps: groups[find(idx_pad[id(p)])].append('%s.%s' % (p['comp'], p['n']))
                misses.append('OPEN %-10s groups: %s' % (net, ' | '.join(','.join(v) for v in groups.values())))
    if verbose:
        print('routes:', len(routes), 'segs:', len(S), 'vias:', len(V), 'errors:', len(errs), 'open:', len(misses))
        for e in errs[:80]: print('  E', e)
        if len(errs) > 80: print('  ... %d more' % (len(errs)-80))
        for m in misses: print('  M', m)
    return errs, misses

def render(path='route26.png', routes=None, vias=None, texts=None, scale=12):
    from PIL import Image, ImageDraw
    if routes is None: routes = []
    if vias is None: vias = []
    pos = b26.POS; pads, _ = b26.check_placement()
    W, H = int(b26.BW*scale), int(b26.BH*scale)
    im = Image.new('RGB', (W, H), (16, 20, 28)); dr = ImageDraw.Draw(im)
    def px(x, y): return (x*scale, (b26.BH-y)*scale)
    dr.rectangle([px(0, b26.BH), px(b26.BW, 0)], outline=(110, 125, 145), width=2)
    for g in range(0, 101, 5):
        dr.line([px(g, 0), px(g, b26.BH)], fill=(26, 31, 42)); 
        if g % 10 == 0: dr.text((g*scale+2, H-12), str(g), fill=(100, 110, 125))
    for g in range(0, 71, 5):
        dr.line([px(0, g), px(b26.BW, g)], fill=(26, 31, 42))
        if g % 10 == 0: dr.text((2, (b26.BH-g)*scale-11), str(g), fill=(100, 110, 125))
    for d, (x, y, r) in pos.items():
        hx, hy = b26.BODY[d]
        if r in (90, 270): hx, hy = hy, hx
        dr.rectangle([px(x-hx, y+hy), px(x+hx, y-hy)], outline=(50, 105, 80), width=1)
        dr.text((px(x, y)[0]-len(d)*3, px(x, y)[1]-5), d, fill=(110, 190, 150))
    # pads
    for p in pads:
        w, h = b26.pad_wh(p)
        c = px(p['x'], p['y'])
        if p['net'] == 'GND': col = (55, 62, 74)
        elif p['net'] == '+5V': col = (150, 70, 45)
        elif p['net'] == '+3V3': col = (140, 110, 40)
        else:
            import hashlib
            hh = hashlib.md5((p['net'] or p['comp']).encode()).digest()
            col = (70+hh[0] % 120, 80+hh[1] % 120, 90+hh[2] % 120)
        box = [px(p['x']-w/2, p['y']+h/2), px(p['x']+w/2, p['y']-h/2)]
        dr.rectangle(box, fill=col, outline=(10, 12, 16))
    # routes
    for rt in routes:
        col = (225, 85, 65) if rt['L'] == 1 else (75, 120, 235)
        pts = [px(x, y) for x, y in rt['pts']]
        dr.line(pts, fill=col, width=max(1, int(round(rt['w']*scale))))
        for q in (pts[0], pts[-1]):
            dr.ellipse([q[0]-2, q[1]-2, q[0]+2, q[1]+2], fill=col)
    for v in vias:
        c = px(v['x'], v['y']); r = max(2, v.get('d', 0.6)/2*scale)
        dr.ellipse([c[0]-r, c[1]-r, c[0]+r, c[1]+r], fill=(215, 215, 215), outline=(30, 30, 30))
        rr = max(1, v.get('drill', 0.3)/2*scale); dr.ellipse([c[0]-rr, c[1]-rr, c[0]+rr, c[1]+rr], fill=(20, 20, 20))
    if texts:
        for t in texts:
            dr.text((t['x']*scale, (b26.BH-t['y'])*scale), t['t'], fill=(225, 215, 140))
    im.save(path)
    return path
