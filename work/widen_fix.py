import json, math

P = r'geoC6.json'
D = json.load(open(P, encoding='utf-8'))['value']
OLD = json.load(open(r'geoC5.json', encoding='utf-8'))['value']
OLDMAP = {l['id']: l['w'] for l in OLD['lines']}
U = 39.3700787
CLR = 0.11
CLR_BOARD = 0.30
BW, BH = 100.0, 70.0

def pad_dims(p):
    s = p.get('pad') or ['RECT', 40, 40, 0]
    t = s[0]
    if t in ('ELLIPSE', 'OVAL'):
        w = s[1]
        h = s[2] / U
    else:
        w = s[1] / U
        h = s[2] / U
    if t == 'ELLIPSE':
        return ('CIRC', w / 2.0, 0, w, h)
    return ('RECT', w / 2.0, h / 2.0, w, h)

def seg_pt(ax, ay, bx, by, px, py):
    dx, dy = bx-ax, by-ay
    L2 = dx*dx+dy*dy
    if L2 == 0: return math.hypot(px-ax, py-ay)
    t = max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L2))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

def seg_seg(a, b):
    ax, ay, bx, by = a; cx, cy, dx, dy = b
    def ccw(x1,y1,x2,y2,x3,y3): return (y3-y1)*(x2-x1) > (y2-y1)*(x3-x1)
    if ccw(ax,ay,bx,by,cx,cy) != ccw(ax,ay,bx,by,dx,dy) and ccw(cx,cy,dx,dy,ax,ay) != ccw(cx,cy,dx,dy,bx,by):
        return 0.0
    return min(seg_pt(ax,ay,bx,by,cx,cy), seg_pt(ax,ay,bx,by,dx,dy),
               seg_pt(cx,cy,dx,dy,ax,ay), seg_pt(cx,cy,dx,dy,bx,by))

def rect_dist(cx, cy, hw, hh, seg, N=36):
    x1, y1, x2, y2 = seg
    best = 1e9
    for k in range(N + 1):
        t = k / N
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        dx = max(0.0, abs(x - cx) - hw)
        dy = max(0.0, abs(y - cy) - hh)
        d = math.hypot(dx, dy)
        if d < best: best = d
    return best

obs = []
for l in D['lines']:
    obs.append(('LINE', l['net'], l['L'], (l['x1'],l['y1'],l['x2'],l['y2']), l['w']/2.0, l['id'], None))
for p in D['pads']:
    d = pad_dims(p)
    obs.append(('PAD', p['net'], p['L'], (p['x'],p['y'],p['x'],p['y']), d, (p['c'] or '')+'.'+str(p['n']), p))
for v in D['vias']:
    obs.append(('VIA', v['net'], 0, (v['x'],v['y'],v['x'],v['y']), (v['dia'] or 0.6)/2.0, 'via', None))

BOARD = [('BOARD','board',0,(0,0,0,BH),0,'top',None),
         ('BOARD','board',0,(0,BH,BW,BH),0,'bottom',None),
         ('BOARD','board',0,(0,0,BW,0),0,'left',None),
         ('BOARD','board',0,(BW,0,BW,BH),0,'right',None)]

TARGET = {
    'GND': 0.60, '+5V': 0.80, '+3V3': 0.70,
    'VSYS': 1.00, 'VBAT': 1.00, 'VBAT_PROT': 1.00, 'BAT_NEG': 0.80,
    'SPK_L+': 0.80, 'SPK_L-': 0.80, 'SPK_R+': 0.80, 'SPK_R-': 0.80,
}

down = []
for l in D['lines']:
    net = l['net']
    if net not in TARGET: continue
    seg = (l['x1'],l['y1'],l['x2'],l['y2'])
    w_now = l['w']
    wmax, why = 999.0, None
    for kind, name, L, s, d, ident, praw in obs:
        if ident == l['id']: continue
        if name == net and kind != 'BOARD': continue
        if kind != 'BOARD' and L not in (0, l['L'], 12): continue
        if kind == 'PAD':
            pd = d
            if pd[0] == 'CIRC':
                dist = seg_seg(seg, s) - pd[1]
                lim = 2.0 * (dist + pd[1] - CLR - pd[1])
            else:
                dist = rect_dist(s[0], s[1], pd[1], pd[2], seg)
                lim = 2.0 * (dist - CLR)
        elif kind == 'BOARD':
            dist = seg_seg(seg, s)
            lim = 2.0 * (dist - CLR_BOARD)
        else:
            dist = seg_seg(seg, s)
            lim = 2.0 * (dist - CLR - d)
        if lim < wmax:
            wmax, why = lim, (kind, name, round(dist,3))
    wmax = max(0.0, wmax)
    if wmax < w_now - 0.015:
        down.append({
            'id': l['id'], 'net': net, 'L': l['L'],
            'x1': round(l['x1'],2), 'y1': round(l['y1'],2),
            'x2': round(l['x2'],2), 'y2': round(l['y2'],2),
            'now': round(w_now,3), 'wmax': round(wmax,3),
            'orig': round(OLDMAP.get(l['id'], l['w']),3),
            'next': round(max(OLDMAP.get(l['id'], 0.25), min(wmax - 0.03, TARGET[net])),3), 'why': why
        })

print('需要收窄的段: %d' % len(down))
from collections import Counter
print(Counter(d['net'] for d in down))
print()
for d in sorted(down, key=lambda z: z['next']):
    print('  %-9s L%d (%.2f,%.2f)->(%.2f,%.2f) 现%.2f 上限%.2f -> %.2f  卡于 %s' % (
        d['net'], d['L'], d['x1'], d['y1'], d['x2'], d['y2'], d['now'], d['wmax'], d['next'], d['why']))

json.dump(down, open(r'widen_fix.json','w'), ensure_ascii=False, indent=1)
print()
print('已存 work/widen_fix.json')
