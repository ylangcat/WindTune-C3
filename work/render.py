import json, math
from PIL import Image, ImageDraw, ImageFont
d = json.load(open('work/dump.json', encoding='utf-8'))['value']
S = 14.0  # px per mm
W, H = int(100*S)+80, int(70*S)+80
img = Image.new('RGB', (W, H), (18, 22, 26))
dr = ImageDraw.Draw(img, 'RGBA')
ox, oy = 40, 40
def P(x, y): return (ox+x*S, oy+y*S)
try:
    f9 = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 11)
    f11 = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
except: f9 = f11 = ImageFont.load_default()

# board
dr.rectangle([P(0,0), P(100,70)], outline=(120,200,120,255), width=3)
# grid 10mm
for gx in range(0,101,10):
    dr.line([P(gx,0),P(gx,70)], fill=(255,255,255,18))
for gy in range(0,71,10):
    dr.line([P(0,gy),P(100,gy)], fill=(255,255,255,18))
    dr.text((4, P(0,gy)[1]-6), str(gy), font=f9, fill=(120,120,120,255))
for gx in range(0,101,10):
    dr.text((P(gx,0)[0]-6, 4), str(gx), font=f9, fill=(120,120,120,255))

# regions (candidate cutouts)
for r in d['regs']:
    poly = r['poly']
    if not poly or poly[0] != 'R': continue
    x, y, w, h = poly[1], poly[2], poly[3], poly[4]
    x1, y1 = x/39.3700787, y/39.3700787
    x2, y2 = (x+w)/39.3700787, (y+h)/39.3700787
    # region coords are cartesian (y up): convert to screen
    sy1, sy2 = 70-y2, 70-y1
    dr.rectangle([P(x1,sy1), P(x2,sy2)], fill=(255,60,60,55), outline=(255,80,80,255), width=2)
    dr.text((P(x1,sy1)[0]+3, P(x1,sy1)[1]+2), 'REGION %.1fx%.1f'%(x2-x1,y2-y1), font=f9, fill=(255,140,140,255))

# lines: colors by net
COL = {'+5V':(255,170,60),'VBAT':(255,80,80),'VSYS':(255,120,160),'VBAT_PROT':(255,60,90),'BAT_NEG':(200,60,60),
       'GND':(70,70,70),'+3V3':(120,180,255),'SPK_L+':(60,230,140),'SPK_L-':(40,180,110),'SPK_R+':(60,200,240),'SPK_R-':(30,150,200),
       'ANT':(255,230,80),'MONO':(200,140,255),'AUDIO_L':(160,255,160),'AUDIO_R':(120,220,255),'PAM_L':(190,255,190),'PAM_R':(150,230,255)}
for l in d['lines']:
    c = COL.get(l['net'], (150,170,190))
    a = 255 if l['L']==1 else 170
    dr.line([P(l['x1'],l['y1']), P(l['x2'],l['y2'])], fill=(c[0],c[1],c[2],a), width=max(1,int(l['w']*S)))
# vias
for v in d['vias']:
    x,y = P(v['x'],v['y']); dr.ellipse([x-3,y-3,x+3,y+3], outline=(200,200,200,220), width=1)
# pads
for p in d['pads']:
    x,y = P(p['x'],p['y'])
    dr.ellipse([x-2.6,y-2.6,x+2.6,y+2.6], fill=(220,190,120,255))
# strings
for s in d['strs']:
    x,y = P(s['x'],s['y'])
    dr.text((x-len(s['t'])*2.6, y-5), s['t'], font=f9, fill=(235,235,235,230))
# comps boxes
for c in d['comps']:
    x,y = P(c['x'],c['y'])
    dr.text((x+4,y-14), c['d'], font=f11, fill=(90,220,255,255))
img.save('work/layout.png')
print('ok', W, H)
