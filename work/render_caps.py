import json
from PIL import Image, ImageDraw, ImageFont
D = json.load(open('work/geo6.json', encoding='utf-8'))['value']
U = 39.3700787
X1, Y1, X2, Y2 = 72.0, 3.8, 94.0, 13.5
S = 62.0
W, H = int((X2-X1)*S), int((Y2-Y1)*S)
img = Image.new('RGB', (W, H), (12, 17, 13)); dr = ImageDraw.Draw(img, 'RGBA')
def P(x, y): return ((x-X1)*S, (Y2-y)*S)
f  = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 14)
fs = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 12)
for gx in range(int(X1), int(X2)+1): dr.line([P(gx,Y1),P(gx,Y2)], fill=(255,255,255,13))
for gy in range(int(Y1), int(Y2)+1): dr.line([P(X1,gy),P(X2,gy)], fill=(255,255,255,13))
COL={'+5V':(255,168,50),'GND':(90,190,255),'MONO':(255,90,180)}
for l in D['lines']:
    if max(l['x1'],l['x2'])<X1-1 or min(l['x1'],l['x2'])>X2+1: continue
    if max(l['y1'],l['y2'])<Y1-1 or min(l['y1'],l['y2'])>Y2+1: continue
    c=COL.get(l['net'],(120,120,120)); w=max(2,int(l['w']*S))
    dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=c+(60 if l['L']==2 else 240,),width=w)
for p in D['pads']:
    if not (X1-1<p['x']<X2+1 and Y1-1<p['y']<Y2+1): continue
    pd=p.get('pad') or ['ELLIPSE',0,0]
    if pd[0]=='RECT': w,h=pd[1]/U,pd[2]/U
    else: w,h=pd[1],pd[2]/U
    if w>6: w=h=1.6
    c=COL.get(p['net'],(190,190,190))
    a=[P(p['x']-w/2,p['y']-h/2)[0],P(p['x']-w/2,p['y']-h/2)[1],P(p['x']+w/2,p['y']+h/2)[0],P(p['x']+w/2,p['y']+h/2)[1]]
    a=[min(a[0],a[2]),min(a[1],a[3]),max(a[0],a[2]),max(a[1],a[3])]
    dr.rectangle(a,fill=(196,142,62,235) if p['L']==12 else (150,120,70,200),outline=c+(255,))
    if pd[0]=='ELLIPSE':
        hr=(pd[2]/U/2)*S
        dr.ellipse([P(p['x'],p['y'])[0]-hr,P(p['x'],p['y'])[1]-hr,P(p['x'],p['y'])[0]+hr,P(p['y']*0+p['y'],p['y'])[1]+hr],fill=(18,22,18,255))
# 模块轮廓底边
dr.line([P(74.128,7.275),P(92.128,7.275)],fill=(255,80,80,220),width=2)
dr.text(P(74.4,7.9),'module bottom edge  y=7.275',font=fs,fill=(255,120,120,240))
# 标注三个电容
def cap(cx,cy,txt,val,col):
    px,py=P(cx,cy)
    dr.ellipse([px-9,py-9,px+9,py+9],outline=col+(255,),width=2)
    dr.text((px-14,py+12),txt,font=fs,fill=col+(255,))
    dr.text((px-22,py+28),val,font=fs,fill=col+(200,))
cap(76.20,6.10,'C22','22uF',(255,230,120))
cap(81.28,6.10,'C8','100nF',(150,255,150))
cap(89.90,6.40,'C5','100nF',(150,255,150))
dr.text((8,8),'C22 x=75.45..76.95   C8 x=80.86..81.70   C5 x=89.48..90.32   (gaps 3.9mm / 7.8mm)',font=f,fill=(235,235,235,240))
dr.text((8,28),'grid 1mm  S=62px/mm   orange=+5V  blue=GND  pink=MONO  translucent=bottom layer',font=fs,fill=(200,200,200,220))
img.save('work/caps_check.png')
print(img.size)
