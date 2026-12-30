import json, math
from PIL import Image, ImageDraw, ImageFont
d = json.load(open('work/dump.json', encoding='utf-8'))['value']
S = 14.0  # px per mm
W, H = int(100*S)+80, int(70*S)+80
img = Image.new('RGB', (W, H), (18, 22, 26))
dr = ImageDraw.Draw(img, 'RGBA')
ox, oy = 40, 40
# EDA 画布 y 轴向上：屏幕 y = oy + (70 - y)*S
def P(x, y): return (ox+x*S, oy+(70.0-y)*S)
try:
    f9 = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 11)
    f11 = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
except Exception:
    f9 = f11 = ImageFont.load_default()

def box(x1, y1, x2, y2):
    a, b = P(x1, y1), P(x2, y2)
    return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]

dr.rectangle(box(0, 0, 100, 70), outline=(120, 200, 120, 255), width=3)
for gx in range(0, 101, 10):
    dr.line([P(gx, 0), P(gx, 70)], fill=(255, 255, 255, 18))
    dr.text((P(gx, 0)[0]-6, H-18), str(gx), font=f9, fill=(120, 120, 120, 255))
for gy in range(0, 71, 10):
    dr.line([P(0, gy), P(100, gy)], fill=(255, 255, 255, 18))
    dr.text((4, P(0, gy)[1]-6), str(gy), font=f9, fill=(120, 120, 120, 255))

for r in d.get('regs',[]):
    poly = r['poly']
    if not poly or poly[0] != 'R':
        continue
    x1, y1 = poly[1]/39.3700787, poly[2]/39.3700787
    x2, y2 = (poly[1]+poly[3])/39.3700787, (poly[2]-poly[4])/39.3700787
    bb = box(x1, y1, x2, y2)
    dr.rectangle(bb, fill=(255, 60, 60, 55), outline=(255, 80, 80, 255), width=2)
    dr.text((bb[0]+3, bb[1]+2), 'REGION %.1fx%.1f' % (x2-x1, y2-y1), font=f9, fill=(255, 140, 140, 255))

COL = {'+5V':(255,170,60),'VBAT':(255,80,80),'VSYS':(255,120,160),'VBAT_PROT':(255,60,90),'BAT_NEG':(200,60,60),
       'GND':(70,70,70),'+3V3':(120,180,255),'SPK_L+':(60,230,140),'SPK_L-':(40,180,110),'SPK_R+':(60,200,240),'SPK_R-':(30,150,200),
       'ANT':(255,230,80),'MONO':(200,140,255),'AUDIO_L':(160,255,160),'AUDIO_R':(120,220,255),'PAM_L':(190,255,190),'PAM_R':(150,230,255)}
for l in d['lines']:
    c = COL.get(l['net'], (150,170,190))
    a = 255 if l['L']==1 else 170
    dr.line([P(l['x1'], l['y1']), P(l['x2'], l['y2'])], fill=(c[0], c[1], c[2], a), width=max(1, int(l['w']*S)))
for v in d['vias']:
    x, y = P(v['x'], v['y']); dr.ellipse([x-3, y-3, x+3, y+3], outline=(210,210,210,230), width=1)
for p in d['pads']:
    x, y = P(p['x'], p['y'])
    dr.ellipse([x-3.4, y-3.4, x+3.4, y+3.4], fill=(230,200,130,255))
for s in d.get('strs',[]):
    x, y = P(s['x'], s['y'])
    if s.get('L') == 4:      # 底层丝印：淡青灰，表示在背面
        dr.text((x-len(s['t'])*2.6, y-5), s['t'], font=f9, fill=(110,135,145,200))
    else:                    # 顶层丝印：白
        dr.text((x-len(s['t'])*2.6, y-5), s['t'], font=f9, fill=(240,240,240,235))
# 位号已写入丝印，不再叠加青色的辅助标注
img.save('work/layout2.png')
print('ok', W, H)
