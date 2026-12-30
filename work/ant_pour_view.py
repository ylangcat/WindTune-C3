# -*- coding: utf-8 -*-
# 顶层 GND 铺铜在天线(ANT)区域的评估图：ant_top_pour_zoom.png / board_top_pour.png
# 输入：POURED2.json（eda.pcb_PrimitivePoured.getAll() 的铺铜填充）、FINAL5.json（最终几何）
import json, math
from PIL import Image, ImageDraw, ImageChops, ImageFont

pj = json.load(open('POURED2.json', encoding='utf-8')); data = json.loads(pj['value'])
F = json.load(open('FINAL5.json', encoding='utf-8'))['value']
SC = 0.254  # 铺铜填充坐标单位 -> mm
MM = 39.3700787


def parse_ring(r):
    pts = []; i = 0; n = len(r)
    while i < n:
        v = r[i]
        if isinstance(v, str):
            cmd = v; i += 1
            if cmd == 'L':
                pts.append((r[i] * SC, r[i + 1] * SC)); i += 2
            elif cmd == 'ARC':
                pts.append((r[i + 1] * SC, r[i + 2] * SC)); i += 3
            else:
                i += 1
        else:
            pts.append((r[i] * SC, r[i + 1] * SC)); i += 2
    return pts


def build_mask_abs(lay, X0, Y1, W, H, ppm):
    mask = Image.new('1', (W, H), 0)
    for p in data:
        if p['layer'] != lay: continue
        for f in p['fills']:
            fm = Image.new('1', (W, H), 0)
            for ring in f['poly']:
                pts = [((x - X0) * ppm, (Y1 - y) * ppm) for x, y in parse_ring(ring)]
                if len(pts) < 3: continue
                xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
                if max(xs) < 0 or min(xs) > W or max(ys) < 0 or min(ys) > H: continue
                tmp = Image.new('1', (W, H), 0); ImageDraw.Draw(tmp).polygon(pts, fill=1)
                fm = ImageChops.logical_xor(fm, tmp)
            mask = ImageChops.lighter(mask, fm)
    return mask


def pt_seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; wx, wy = p[0] - a[0], p[1] - a[1]; L = vx * vx + vy * vy
    t = 0 if L == 0 else max(0, min(1, (wx * vx + wy * vy) / L))
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy), (a[0] + t * vx, a[1] + t * vy)


# ---------------- 1) 天线区放大 ----------------
X0, Y0, X1, Y1 = 80.0, 35.5, 99.0, 49.5; ppm = 60
W = int((X1 - X0) * ppm); H = int((Y1 - Y0) * ppm)
P = lambda x, y: ((x - X0) * ppm, (Y1 - y) * ppm)
topm = build_mask_abs(1, X0, Y1, W, H, ppm)
botm = build_mask_abs(2, X0, Y1, W, H, ppm)
img = Image.new('RGB', (W, H), (18, 22, 30)); px = img.load()
td = list(topm.getdata()); bd = list(botm.getdata())
for yy in range(H):
    row = yy * W
    for xx in range(W):
        r, g, b = 18, 22, 30
        if bd[row + xx]: r, g, b = (38, 58, 92)
        if td[row + xx]: r, g, b = (52, 92, 74)
        px[xx, yy] = (r, g, b)
dr = ImageDraw.Draw(img, 'RGBA')
poly = F['regions'][0]['poly']; ko = []; i = 0
while i < len(poly):
    if isinstance(poly[i], str): i += 1; continue
    ko.append((poly[i] * 0.0254, poly[i + 1] * 0.0254)); i += 2
dr.polygon([P(*q) for q in ko], fill=(255, 70, 70, 46))
dr.line([P(*q) for q in ko] + [P(*ko[0])], fill=(255, 95, 95, 255), width=2)
for l in F['lines']:
    if not (X0 < max(l['x1'], l['x2']) and X1 > min(l['x1'], l['x2']) and Y0 < max(l['y1'], l['y2']) and Y1 > min(l['y1'], l['y2'])): continue
    if l['L'] == 2:
        dr.line([P(l['x1'], l['y1']), P(l['x2'], l['y2'])], fill=(90, 130, 200, 130), width=max(1, int(l['w'] * ppm)))
    elif l['net'] == 'ANT':
        dr.line([P(l['x1'], l['y1']), P(l['x2'], l['y2'])], fill=(255, 214, 64, 255), width=max(2, int(l['w'] * ppm)))
    elif l['net'] == 'GND':
        dr.line([P(l['x1'], l['y1']), P(l['x2'], l['y2'])], fill=(150, 150, 160, 255), width=max(1, int(l['w'] * ppm)))
    else:
        dr.line([P(l['x1'], l['y1']), P(l['x2'], l['y2'])], fill=(205, 120, 120, 255), width=max(1, int(l['w'] * ppm)))
fnt = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 15)
fnt2 = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
for p in F['pads']:
    if not (X0 - 1 < p['x'] < X1 + 1 and Y0 - 1 < p['y'] < Y1 + 1): continue
    pd = p['pad']; sh = pd[0]
    if sh == 'RECT': w, h = pd[1] / MM, pd[2] / MM
    else: w = h = (pd[2] / MM if len(pd) > 2 else pd[1] / MM)
    if w < 0.05: continue
    c = (255, 214, 64) if p['net'] == 'ANT' else ((120, 160, 230) if p['net'] == 'GND' else (215, 215, 215))
    a = P(p['x'] - w / 2, p['y'] + h / 2); b = P(p['x'] + w / 2, p['y'] - h / 2)
    box = [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
    if sh == 'RECT': dr.rectangle(box, outline=c + (255,), width=2)
    else: dr.ellipse(box, outline=c + (255,), width=2)
    if p['net'] == 'GND' and p['L'] == 12: dr.text((box[0] + 3, box[1] + 2), 'GND', font=fnt, fill=(160, 200, 255, 255))
for v in F['vias']:
    if X0 < v['x'] < X1 and Y0 < v['y'] < Y1:
        r = v['d'] / 2 * ppm; cx, cy = P(v['x'], v['y'])
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(235, 235, 235, 255), fill=(120, 120, 130, 255), width=1)
# 最近铜点与标注
ant = [l for l in F['lines'] if l['net'] == 'ANT']
segs = []
for p in data:
    if p['layer'] != 1: continue
    for f in p['fills']:
        for ring in f['poly']:
            pts = [q for q in parse_ring(ring) if 80 < q[0] < 99 and 35.5 < q[1] < 49.5]
            for j in range(len(pts)): segs.append((pts[j], pts[(j + 1) % len(pts)]))
OFF = {0: (-70, -44), 1: (34, 52), 2: (-96, -46)}
for k, l in enumerate(ant):
    a = (l['x1'], l['y1']); b = (l['x2'], l['y2'])
    cv = min((s[0] for s in segs), key=lambda q: pt_seg(q, a, b))
    d, foot = pt_seg(cv, a, b)
    txt = '%.2f mm' % (d - l['w'] / 2)
    pa, pb = P(*foot), P(*cv)
    dr.line([pa, pb], fill=(255, 255, 255, 240), width=2)
    for q in (pa, pb): dr.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=(255, 255, 255, 255))
    m = ((pa[0] + pb[0]) / 2 + OFF[k][0], (pa[1] + pb[1]) / 2 + OFF[k][1])
    bb = dr.textbbox((0, 0), txt, font=fnt2)
    dr.line([((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2), (m[0] + bb[2] / 2, m[1] + bb[3] / 2 + 4)], fill=(255, 255, 255, 140), width=1)
    dr.rectangle([m[0] - 4, m[1] - 2, m[0] + bb[2] + 4, m[1] + bb[3] + 8], fill=(15, 20, 28, 225))
    dr.text((m[0], m[1]), txt, font=fnt2, fill=(255, 240, 180, 255))
# J3 中心盘沿 -> 铜
dmin = (9, None)
for s in segs:
    for q in s:
        dd = math.hypot(q[0] - 94, q[1] - 45)
        if dd < dmin[0]: dmin = (dd, q)
q = dmin[1]
edge = (94 + 1.25 * (q[0] - 94) / dmin[0], 45 + 1.25 * (q[1] - 45) / dmin[0])
pa, pb = P(*edge), P(*q)
dr.line([pa, pb], fill=(255, 255, 255, 240), width=2)
for t in (pa, pb): dr.ellipse([t[0] - 4, t[1] - 4, t[0] + 4, t[1] + 4], fill=(255, 255, 255, 255))
txt = '%.2f mm' % (dmin[0] - 1.25)
m = ((pa[0] + pb[0]) / 2 + 26, (pa[1] + pb[1]) / 2 - 26)
bb = dr.textbbox((0, 0), txt, font=fnt2)
dr.rectangle([m[0] - 4, m[1] - 2, m[0] + bb[2] + 4, m[1] + bb[3] + 8], fill=(15, 20, 28, 225))
dr.text((m[0], m[1]), txt, font=fnt2, fill=(255, 240, 180, 255))
lg = [('顶层 GND 铺铜 (L1)', (52, 92, 74)), ('底层 GND 铺铜 (L2)', (38, 58, 92)), ('ANT 馈线 0.5mm', (255, 214, 64)),
      ('RF 禁布区边界', (255, 70, 70)), ('铺铜退让禁布区 0.10mm', (15, 20, 28))]
x0, y0 = 14, 14
dr.rectangle([x0 - 8, y0 - 8, x0 + 250, y0 + len(lg) * 24 + 8], fill=(12, 16, 22, 210), outline=(120, 130, 140, 180))
for i2, (t, c) in enumerate(lg):
    dr.rectangle([x0, y0 + 5 + i2 * 24, x0 + 16, y0 + 17 + i2 * 24], fill=c + (255,))
    dr.text((x0 + 24, y0 + i2 * 24), t, font=fnt, fill=(235, 238, 242, 255))
img.save('ant_top_pour_zoom.png'); print('saved ant_top_pour_zoom.png', img.size)

# ---------------- 2) 整板 ----------------
ppm2 = 14; W2, H2 = 100 * ppm2, 70 * ppm2
t2 = build_mask_abs(1, 0, 70, W2, H2, ppm2); b2 = build_mask_abs(2, 0, 70, W2, H2, ppm2)
img2 = Image.new('RGB', (W2, H2), (16, 20, 28)); px = img2.load()
td = list(t2.getdata()); bd = list(b2.getdata())
for yy in range(H2):
    row = yy * W2
    for xx in range(W2):
        r, g, b = 16, 20, 28
        if bd[row + xx]: r, g, b = (34, 50, 80)
        if td[row + xx]: r, g, b = (40, 78, 64)
        px[xx, yy] = (r, g, b)
d2 = ImageDraw.Draw(img2, 'RGBA'); P2 = lambda x, y: (x * ppm2, (70 - y) * ppm2)
for r in F['regions']:
    arr = r['poly']; pts = []; i = 0
    while i < len(arr):
        if arr[i] == 'L': i += 1; continue
        pts.append(P2(arr[i] / MM, arr[i + 1] / MM)); i += 2
    if pts: d2.polygon(pts, outline=(255, 95, 95, 255))
for l in F['lines']:
    c = (255, 214, 64) if l['net'] == 'ANT' else ((190, 190, 200) if l['net'] == 'GND' else (200, 130, 120))
    d2.line([P2(l['x1'], l['y1']), P2(l['x2'], l['y2'])], fill=(c[0], c[1], c[2], 235 if l['L'] == 1 else 150), width=max(1, int(l['w'] * ppm2)))
for v in F['vias']:
    r = v['d'] / 2 * ppm2; cx, cy = P2(v['x'], v['y']); d2.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(230, 230, 230, 255), fill=(110, 110, 120, 255))
for p in F['pads']:
    pd = p['pad']; sh = pd[0]
    if sh == 'RECT': w, h = pd[1] / MM, pd[2] / MM
    else: w = h = (pd[2] / MM if len(pd) > 2 else pd[1] / MM)
    if w < 0.05: continue
    c = (255, 214, 64) if p['net'] == 'ANT' else ((120, 160, 230) if p['net'] == 'GND' else (210, 210, 210))
    a = P2(p['x'] - w / 2, p['y'] + h / 2); b = P2(p['x'] + w / 2, p['y'] - h / 2)
    box = [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
    if sh == 'RECT': d2.rectangle(box, outline=c + (255,), width=1)
    else: d2.ellipse(box, outline=c + (255,), width=1)
d2.text((10, 8), 'Top GND pour (green) + bottom GND pour (blue)', fill=(225, 230, 235, 255))
img2.save('board_top_pour.png'); print('saved board_top_pour.png', img2.size)
