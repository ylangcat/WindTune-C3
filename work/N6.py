import json, math

P = r'geoN.json'
D = json.load(open(P, encoding='utf-8'))['value']
U = 39.3700787
CLR = 0.155
CLR_BOARD = 0.35
BW, BH = 100.0, 70.0

def pad_dims(p):
    s = p.get('pad') or ['RECT', 40, 40, 0]
    t = s[0]
    if t in ('ELLIPSE', 'OVAL'):
        w = s[1]; h = s[2] / U
    else:
        w = s[1] / U; h = s[2] / U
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

def rect_dist(cx, cy, hw, hh, seg, N=48):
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

TARGET = {'+5V': 0.80, '+3V3': 0.70, 'GND': 0.60}

plan = []
for l in D['lines']:
    net = l['net']
    if net not in TARGET: continue
    w_now = l['w']
    if w_now >= TARGET[net] - 0.04: continue
    seg = (l['x1'],l['y1'],l['x2'],l['y2'])
    ln = math.hypot(l['x2']-l['x1'], l['y2']-l['y1'])
    if ln < 0.8: continue
    wmax, why = 999.0, None
    for kind, name, L, s, d, ident, praw in obs + BOARD:
        if ident == l['id']: continue
        if name == net and kind != 'BOARD': continue
        if kind != 'BOARD' and L not in (0, l['L'], 12): continue
        if kind == 'PAD':
            pd = d
            if pd[0] == 'CIRC':
                edge = seg_seg(seg, s) - pd[1]
            else:
                edge = rect_dist(s[0], s[1], pd[1], pd[2], seg)
            lim = 2.0 * (edge - CLR)
        elif kind == 'BOARD':
            lim = 2.0 * (seg_seg(seg, s) - CLR_BOARD)
        else:
            lim = 2.0 * (seg_seg(seg, s) - CLR - d)
        if lim < wmax:
            wmax, why = lim, (kind, name, round(seg_seg(seg, s), 3))
    wmax = max(0.0, wmax)
    nxt = round(min(wmax - 0.03, TARGET[net]), 3)
    if nxt < w_now + 0.04: continue
    plan.append({'id': l['id'], 'net': net, 'L': l['L'],
                 'x1': round(l['x1'],2), 'y1': round(l['y1'],2),
                 'x2': round(l['x2'],2), 'y2': round(l['y2'],2),
                 'len': round(ln,2), 'now': round(w_now,3), 'wmax': round(wmax,3),
                 'next': nxt, 'why': why})

print('可加宽段: %d  (CLR=%.3fmm)' % (len(plan), CLR))
tot = 0
for d in sorted(plan, key=lambda z: -z['len']):
    print('  %-6s L%d (%6.2f,%6.2f)->(%6.2f,%6.2f) len%5.2f  %5.3f->%5.3f  上限%.3f 卡于%s'
          % (d['net'], d['L'], d['x1'],d['y1'],d['x2'],d['y2'], d['len'], d['now'], d['next'], d['wmax'], d['why']))
    tot += d['len']
print('累计长度 %.1fmm' % tot)
json.dump(plan, open(r'N6_plan.json','w'), ensure_ascii=False, indent=1)
