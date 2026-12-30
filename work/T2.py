import json, math
D = json.load(open('work/tsilk.json', encoding='utf-8'))['value']
U = 39.3700787

def num(v):
    v = float(v)
    return v/U if v > 20 else v

def pad_half(shape):
    if not shape: return (0.5, 0.5)
    k = shape[0]
    if k in ('ELLIPSE','OVAL'):
        w, h = num(shape[1]), num(shape[2]) if len(shape)>2 else num(shape[1])
        return (max(w,h)/2.0, max(w,h)/2.0)
    if k == 'RECT':
        w, h = num(shape[1]), num(shape[2])
        return (w/2.0, h/2.0)
    return (0.5, 0.5)

# --- 器件本体框：由自身焊盘 bbox 决定 ---
for c in D['comps']:
    xs, ys = [], []
    for p in c['pads']:
        hw, hh = pad_half(p['shape'])
        xs += [p['x']-hw, p['x']+hw]; ys += [p['y']-hh, p['y']+hh]
    if not xs: xs=[c['x']-1, c['x']+1]; ys=[c['y']-0.5, c['y']+0.5]
    c['box'] = (min(xs), min(ys), max(xs), max(ys))

for c in sorted(D['comps'], key=lambda z: z['d']):
    b = c['box']
    print(f"{c['d']:5s} {c['fp'][:26]:28s} c=({c['x']:6.2f},{c['y']:6.2f}) box {b[2]-b[0]:5.2f}x{b[3]-b[1]:5.2f} @ ({b[0]:.2f},{b[1]:.2f}) pads={len(c['pads'])}")
print()
print('未归属焊盘数:', len(D['pads']) - sum(len(c['pads']) for c in D['comps']), '/', len(D['pads']))
