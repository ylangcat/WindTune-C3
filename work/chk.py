import json, math
D = json.load(open(r'geo.json', encoding='utf-8'))['value']
U = 39.3700787
CLR = 0.20          # 设计规则间距 mm
BOARD = (0, 0, 100, 70)

def seg_pt(ax, ay, bx, by, px, py):
    dx, dy = bx-ax, by-ay
    L2 = dx*dx+dy*dy
    if L2 == 0: return math.hypot(px-ax, py-ay)
    t = max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L2))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

def seg_seg(a, b):
    ax,ay,bx,by = a; cx,cy,dx,dy = b
    def ccw(x1,y1,x2,y2,x3,y3): return (y3-y1)*(x2-x1) > (y2-y1)*(x3-x1)
    if ccw(ax,ay,bx,by,cx,cy) != ccw(ax,ay,bx,by,dx,dy) and ccw(cx,cy,dx,dy,ax,ay) != ccw(cx,cy,dx,dy,bx,by):
        return 0.0
    return min(seg_pt(ax,ay,bx,by,cx,cy), seg_pt(ax,ay,bx,by,dx,dy),
               seg_pt(cx,cy,dx,dy,ax,ay), seg_pt(cx,cy,dx,dy,bx,by))

def pad_r(p):
    s = p['pad'] or ['RECT', 40, 40, 0]
    return max(s[1], s[2] if s[2]>1 else s[1])/2/U

def collect(skip_nets=('SPK_L+','SPK_L-','SPK_R+','SPK_R-')):
    obs = []
    for l in D['lines']:
        if l['net'] in skip_nets: continue
        obs.append(('LINE', l['net'], l['L'], (l['x1'],l['y1'],l['x2'],l['y2']), l['w']/2))
    for p in D['pads']:
        if p['net'] in skip_nets: continue
        obs.append(('PAD', p['c']+'.'+p['n']+'['+p['net']+']', p['L'], (p['x'],p['y'],p['x'],p['y']), pad_r(p)))
    for v in D['vias']:
        if v['net'] in skip_nets: continue
        obs.append(('VIA', v['net'], 0, (v['x'],v['y'],v['x'],v['y']), (v['dia'] or 0.6)/2))
    return obs

def check(path, layer, width, net, verbose=True):
    """path: [(x,y),...] on given layer. returns list of (dist, who)"""
    obs = collect()
    bad = []
    for i in range(len(path)-1):
        a = (path[i][0], path[i][1], path[i+1][0], path[i+1][1])
        for kind, name, L, seg, r in obs:
            if L not in (0, layer, 12): continue
            d = seg_seg(a, seg)
            need = CLR + width/2 + r
            if d < need - 1e-9:
                bad.append((round(d,3), round(need,3), kind, name, seg))
    # 同网线段端点重合是允许的, 简化: 只要同网就跳过
    if verbose:
        print(f'  [{net}] L{layer} w{width} -> {len(bad)} 处过近')
        for b in bad[:12]: print('    ', b)
    return bad
