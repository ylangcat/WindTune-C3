import json, math
D = json.load(open(r'geo6.json', encoding='utf-8'))['value']
pads, lines, vias = D['pads'], D['lines'], D['vias']
parent = {}

def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a

def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb

def NL(i):
    l = lines[i]
    return (l['x1'], l['y1'], l['x2'], l['y2'])

def pt_on_seg(seg, x, y, eps):
    x1, y1, x2, y2 = seg
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(x - x1, y - y1) <= eps
    t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L2))
    return math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= eps

def segs_touch(a, b, eps=0.12):
    ax, ay, bx, by = a
    cx, cy, dx_, dy_ = b
    for p in ((ax, ay), (bx, by)):
        if pt_on_seg(b, p[0], p[1], eps):
            return True
    for p in ((cx, cy), (dx_, dy_)):
        if pt_on_seg(a, p[0], p[1], eps):
            return True
    return False

for i in range(len(lines)):
    for j in range(i + 1, len(lines)):
        if lines[i]['L'] != lines[j]['L'] or lines[i]['net'] != lines[j]['net']:
            continue
        if segs_touch(NL(i), NL(j)):
            union(('L', i), ('L', j))

for i, l in enumerate(lines):
    for j, p in enumerate(pads):
        if p['net'] != l['net']:
            continue
        if p['L'] not in (0, l['L'], 12):
            continue
        if pt_on_seg(NL(i), p['x'], p['y'], 0.40):
            union(('L', i), ('P', j))

for i, l in enumerate(lines):
    for j, v in enumerate(vias):
        if v['net'] != l['net']:
            continue
        if pt_on_seg(NL(i), v['x'], v['y'], 0.30):
            union(('L', i), ('V', j))

for j, p in enumerate(pads):
    for k, v in enumerate(vias):
        if p['net'] != v['net']:
            continue
        if math.hypot(p['x'] - v['x'], p['y'] - v['y']) < 0.45:
            union(('P', j), ('V', k))

for net in ['SPK_L+','SPK_L-','SPK_R+','SPK_R-','+5V','GND','MONO','PAM_L','PAM_R']:
    g = {}
    for i, l in enumerate(lines):
        if l['net'] == net:
            g.setdefault(find(('L', i)), []).append(('line', i))
    for j, p in enumerate(pads):
        if p['net'] == net:
            g.setdefault(find(('P', j)), []).append(('pad', j))
    for k, v in enumerate(vias):
        if v['net'] == net:
            g.setdefault(find(('V', k)), []).append(('via', k))
    print('==', net, len(g), 'islands')
    for root, mem in sorted(g.items(), key=lambda kv: -len(kv[1])):
        parts = []
        for t, i in mem:
            if t == 'pad':
                parts.append('PAD%d.%s@(%.1f,%.1f)' % (0, pads[i]['n'], pads[i]['x'], pads[i]['y']))
            elif t == 'via':
                parts.append('VIA@(%.1f,%.1f)' % (vias[i]['x'], vias[i]['y']))
            else:
                parts.append('L%d@(%.1f,%.1f)' % (lines[i]['L'], lines[i]['x1'], lines[i]['y1']))
        print('   n=%d' % len(mem), ', '.join(parts[:7]), '...' if len(parts) > 7 else '')
