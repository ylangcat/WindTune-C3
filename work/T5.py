import json, math
D = json.load(open('work/tsilk2.json', encoding='utf-8'))['value']
U = 39.3700787

def mm1(v):
    v = float(v)
    return v/U if v > 12 else v          # 兼顾 mm / mil 两种存储

def pad_half(shape):
    if not shape: return (0.30, 0.30)
    k = shape[0]
    if k in ('ELLIPSE','OVAL'):
        d = max(mm1(shape[1]), mm1(shape[2]) if len(shape) > 2 else 0)
        return (d/2.0, d/2.0)
    if k == 'RECT':
        return (mm1(shape[1])/2.0, mm1(shape[2])/2.0)
    return (0.30, 0.30)

def rects_overlap(a, b, pad=0.0):
    ox = min(a[2], b[2]) - max(a[0], b[0]) + 2*pad
    oy = min(a[3], b[3]) - max(a[1], b[1]) + 2*pad
    return ox*oy if (ox > 0 and oy > 0) else 0.0

FS, LW, CW = 0.70, 0.10, 0.62           # 字高 / 线宽 / 字宽系数

def text_box(cx, cy, s, fs=FS):
    w = CW*fs*len(s) + LW
    h = fs
    return (cx-w/2, cy-h/2, cx+w/2, cy+h/2)

# --- 障碍物 ---
pads_top = []
for p in D['pads']:
    if p['L'] not in (1, 12): continue
    hw, hh = pad_half(p['shape'])
    pads_top.append((p['x']-hw, p['y']-hh, p['x']+hw, p['y']+hh, p['net'], p['n']))

silk_top = []
for s in D['strs']:
    if s['L'] != 3: continue
    w = CW*s['fs']*len(s['t']) + s['lw']
    silk_top.append((s['x']-w/2, s['y']-s['fs']/2, s['x']+w/2, s['y']+s['fs']/2, s['t']))

# --- 本体框 ---
for c in D['comps']:
    xs, ys = [], []
    for p in c['pins']:
        hw, hh = pad_half(p['shape'])
        xs += [p['x']-hw, p['x']+hw]; ys += [p['y']-hh, p['y']+hh]
    if not xs: xs = [c['x']-0.6, c['x']+0.6]; ys = [c['y']-0.3, c['y']+0.3]
    c['box'] = (min(xs), min(ys), max(xs), max(ys))

BOARD = (0.6, 0.6, 99.4, 69.4)
DIRS = [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]
GAPS = [0.30, 0.55, 0.85, 1.20, 1.70, 2.30]
placed = []
plan = []

for c in sorted(D['comps'], key=lambda z: z['d']):
    s = c['d']
    bx = c['box']; bw, bh = bx[2]-bx[0], bx[3]-bx[1]
    cx0, cy0 = (bx[0]+bx[2])/2, (bx[1]+bx[3])/2
    best = None
    for gi, g in enumerate(GAPS):
        for dx, dy in DIRS:
            L = math.hypot(dx, dy)
            ux, uy = dx/L, dy/L
            # 水平方向让开半宽+半字宽，垂直方向让开半高+半字高
            offx = (bw/2)*abs(ux) + (CW*FS*len(s)+LW)/2*abs(uy) + (CW*FS*len(s)+LW)/2*abs(ux) + g*abs(ux)
            offy = (bh/2)*abs(uy) + FS/2*abs(ux) + FS/2*abs(uy) + g*abs(uy)
            px, py = cx0 + ux*(offx), cy0 + uy*(offy)
            tb = text_box(px, py, s)
            cost = 0.0
            if tb[0] < BOARD[0] or tb[1] < BOARD[1] or tb[2] > BOARD[2] or tb[3] > BOARD[3]:
                cost += 500.0
            for r in pads_top:
                cost += 60.0*rects_overlap(tb, r[:4], 0.18)
            for r in silk_top:
                cost += 40.0*rects_overlap(tb, r[:4], 0.12)
            for r in placed:
                cost += 45.0*rects_overlap(tb, r[:4], 0.15)
            cost += 0.30*gi + 0.05*g          # 轻微偏好靠近本体
            if best is None or cost < best[0]:
                best = (cost, px, py, tb, (dx,dy), g)
    cost, px, py, tb, d, g = best
    placed.append(tb + (s,))
    plan.append({'d': s, 'x': round(px,3), 'y': round(py,3), 'cost': round(cost,2),
                 'dir': d, 'gap': g, 'w': round(tb[2]-tb[0],2)})

bad = [p for p in plan if p['cost'] > 0.05]
print('总标注', len(plan), ' 有冲突的:', len(bad))
for p in sorted(plan, key=lambda z: -z['cost']):
    flag = '  <== 冲突' if p['cost'] > 0.05 else ''
    print(f"  {p['d']:5s} ({p['x']:6.2f},{p['y']:6.2f}) w={p['w']:.2f} dir={p['dir']} gap={p['gap']} cost={p['cost']}{flag}")
json.dump(plan, open('work/silk_plan.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
