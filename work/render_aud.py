import json, math, sys
from PIL import Image, ImageDraw, ImageFont
src = sys.argv[1] if len(sys.argv) > 1 else 'work/geo6.json'
X1,Y1,X2,Y2 = [float(v) for v in (sys.argv[2:6] if len(sys.argv)>5 else (62,2,98,18))]
S = float(sys.argv[6]) if len(sys.argv) > 6 else 40.0
out = sys.argv[7] if len(sys.argv) > 7 else 'work/aud.png'
D = json.load(open(src, encoding='utf-8'))['value']
U = 39.3700787
W,H = int((X2-X1)*S), int((Y2-Y1)*S)
img = Image.new('RGB',(W,H),(10,16,12)); dr = ImageDraw.Draw(img,'RGBA')
def P(x,y): return ((x-X1)*S,(Y2-y)*S)
try:
    f  = ImageFont.truetype("C:/Windows/Fonts/consola.ttf",12)
    fs = ImageFont.truetype("C:/Windows/Fonts/consola.ttf",10)
except: f=fs=None
for gx in range(int(X1),int(X2)+1): dr.line([P(gx,Y1),P(gx,Y2)],fill=(255,255,255,18))
for gy in range(int(Y1),int(Y2)+1): dr.line([P(X1,gy),P(X2,gy)],fill=(255,255,255,18))
COL={'+5V':(255,170,60),'GND':(120,200,255),'MONO':(255,110,190),
     'PAM_L':(140,255,140),'PAM_R':(180,150,255),'AUDIO_L':(255,240,120),'AUDIO_R':(120,255,240)}
# 焊盘
for p in D['pads']:
    x,y = p['x'],p['y']
    if not (X1-1<=x<=X2+1 and Y1-1<=y<=Y2+1): continue
    pd = p.get('pad') or ['ELLIPSE',0,0]
    sh = pd[0]; a,b = pd[1],pd[2]
    if sh=='RECT':
        w,h = a/U, b/U
    elif sh=='ELLIPSE':
        w,h = b/U, b/U
    else:
        w,h = 1,1
    if w<0.05 or w>8: w=h=1.0
    c = COL.get(p['net'],(200,200,200))
    a1=P(x-w/2,y+h/2); b1=P(x+w/2,y-h/2)
    lay = p.get('L',1)
    dr.ellipse([a1[0],a1[1],b1[0],b1[1]], outline=c+(255,), width=2 if lay==12 else 1)
    if lay==12: dr.ellipse([a1[0]+3,a1[1]+3,b1[0]-3,b1[1]-3], fill=c+(70,))
    if f: dr.text((a1[0],a1[1]-11), '%s.%s'%(p['n'],p['net'][:4]), font=fs, fill=c+(230,))
for l in D['lines']:
    c = COL.get(l['net'],(150,150,150))
    L = l['L']; w = max(2,int(l['w']*S))
    a=P(l['x1'],l['y1']); b=P(l['x2'],l['y2'])
    if L==1: dr.line([a,b], fill=c+(230,), width=w)
    else:     dr.line([a,b], fill=c+(70,), width=w)
for v in D['vias']:
    c = COL.get(v['net'],(200,200,200)); x,y=v['x'],v['y']
    a=P(x-0.3,y+0.3); b=P(x+0.3,y-0.3)
    dr.ellipse([a[0],a[1],b[0],b[1]], fill=c+(120,), outline=c+(255,))
# 模块轮廓 18x21
cx,cy,Wd,Hd = 83.13,17.775,18.0,21.0
dr.rectangle([P(cx-Wd/2,cy+Hd/2)[0],P(cx-Wd/2,cy+Hd/2)[1],P(cx+Wd/2,cy-Hd/2)[0],P(cx+Wd/2,cy-Hd/2)[1]], outline=(255,80,80,200), width=2)
if f: dr.text((P(cx-Wd/2,cy+Hd/2)[0]+3, P(cx-Wd/2,cy+Hd/2)[1]+2), 'MODULE 18x21 (no parts under)', font=fs, fill=(255,120,120,230))
# 标尺
dr.text((4,4), 'x %.1f..%.1f  y %.1f..%.1f   S=%.0fpx/mm'%(X1,X2,Y1,Y2,S), font=f, fill=(255,255,255,220))
img.save(out); print(out, img.size)
