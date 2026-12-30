import json, math, sys

P = r'geoC5.json'
D = json.load(open(P, encoding='utf-8'))['value']
U = 39.3700787
CLR = 0.20

def pad_r(p):
    s = p.get('pad') or ['RECT', 40, 40, 0]
    if s[0] == 'ELLIPSE':
        return s[1] / 2.0
    return max(s[1], s[2]) / 2.0 / U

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

obs = []
for l in D['lines']:
    obs.append(('LINE', l['net'], l['L'], (l['x1'],l['y1'],l['x2'],l['y2']), l['w']/2, l['id']))
for p in D['pads']:
    obs.append(('PAD', p['net'], p['L'], (p['x'],p['y'],p['x'],p['y']), pad_r(p), (p['c'] or '')+'.'+str(p['n'])))
for v in D['vias']:
    obs.append(('VIA', v['net'], 0, (v['x'],v['y'],v['x'],v['y']), (v['dia'] or 0.6)/2, 'via'+str(v['x'])))

TARGET = {
    'GND': 0.60, '+5V': 0.80, '+3V3': 0.70,
    'VSYS': 1.00, 'VBAT': 1.00, 'VBAT_PROT': 1.00, 'BAT_NEG': 0.80,
    'SPK_L+': 0.80, 'SPK_L-': 0.80, 'SPK_R+': 0.80, 'SPK_R-': 0.80,
}

plan = []
for l in D['lines']:
    net = l['net']
    if net not in TARGET: continue
    cur, tgt = l['w'], TARGET[net]
    if tgt <= cur + 1e-6: continue
    seg = (l['x1'],l['y1'],l['x2'],l['y2'])
    wmax, blocker = 999.0, None
    for kind, name, L, s, r, ident in obs:
        if ident == l['id']: continue
        if name == net: continue
        if L not in (0, l['L'], 12): continue
        d = seg_seg(seg, s)
        lim = 2.0 * (d - CLR - r)
        if lim < wmax:
            wmax, blocker = lim, (kind, name, round(d,3))
    wfin = round(min(tgt, max(cur, wmax - 0.01)), 3)
    plan.append({
        'id': l['id'], 'net': net, 'L': l['L'],
        'x1': round(l['x1'],2), 'y1': round(l['y1'],2),
        'x2': round(l['x2'],2), 'y2': round(l['y2'],2),
        'cur': round(cur,3), 'tgt': tgt, 'wmax': round(wmax,3), 'wfin': wfin,
        'blk': blocker
    })

okc = [p for p in plan if p['wfin'] >= p['tgt'] - 1e-6]
part = [p for p in plan if p['cur'] + 1e-6 < p['wfin'] < p['tgt'] - 1e-6]
blk = [p for p in plan if p['wfin'] <= p['cur'] + 1e-6]

print('待加粗段: %d  达标:%d  部分:%d  无法加粗:%d' % (len(plan), len(okc), len(part), len(blk)))
print()
for net in TARGET:
    ps = [p for p in plan if p['net'] == net]
    if not ps: continue
    a = len([p for p in ps if p['wfin'] >= p['tgt']-1e-6])
    b = len([p for p in ps if p['cur'] < p['wfin'] < p['tgt']-1e-6])
    c = len([p for p in ps if p['wfin'] <= p['cur']+1e-6])
    print('  %-11s 目标%.2f  共%3d 段  达标%3d  部分%3d  卡住%3d' % (net, TARGET[net], len(ps), a, b, c))
print()
print('=== 无法加粗 / 只加不到一半的段（需人工判断）===')
for p in sorted(plan, key=lambda z: z['wmax']):
    if p['wfin'] < p['tgt'] - 0.02:
        print('  %-9s L%d (%.2f,%.2f)->(%.2f,%.2f)  当前%.2f 目标%.2f 上限%.2f -> %.2f  卡住于 %s' % (
            p['net'], p['L'], p['x1'], p['y1'], p['x2'], p['y2'], p['cur'], p['tgt'], p['wmax'], p['wfin'], p['blk']))

json.dump(plan, open(r'widen_plan.json','w'), ensure_ascii=False, indent=1)
print()
print('plan 已存 work/widen_plan.json')
