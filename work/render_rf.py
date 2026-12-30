import json, math
from PIL import Image, ImageDraw, ImageFont
D = json.load(open('work/dump.json', encoding='utf-8'))['value']
U = 39.3700787
X1,Y1,X2,Y2 = 81.0, 37.0, 99.0, 50.0
S = 46.0
W,H = int((X2-X1)*S), int((Y2-Y1)*S)
img = Image.new('RGB', (W,H), (14,22,16))
dr = ImageDraw.Draw(img, 'RGBA')
def P(x,y): return ((x-X1)*S, (Y2-y)*S)
f = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
fs = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 11)

# 1mm 网格
for gx in range(int(X1), int(X2)+1):
    dr.line([P(gx,Y1),P(gx,Y2)], fill=(255,255,255,14))
for gy in range(int(Y1), int(Y2)+1):
    dr.line([P(X1,gy),P(X2,gy)], fill=(255,255,255,14))

# 禁布区（黑格填充）
for r in D.get('regs',[]):
    p=r['poly']
    if p[0]!='R': continue
    x1=p[1]/U; ytop=p[2]/U; w=p[3]/U; h=p[4]/U
    a=P(x1,ytop); b=P(x1+w,ytop-h)
    dr.rectangle([a[0],a[1],b[0],b[1]], fill=(0,0,0,120), outline=(160,160,160,200), width=1)
    step=7
    for d in range(int(a[0]-b[1]), int(b[0]-a[1]), step):
        dr.line([(a[0]+d, b[1]), (a[0]+d+(a[1]-b[1]), a[1])], fill=(120,140,120,70))

COL = {'GND':(150,40,40),'+5V':(210,110,40),'ANT':(250,225,70),'AUDIO_L':(80,180,80),
       'AUDIO_R':(80,160,200),'PAM_L':(140,220,140),'PAM_R':(120,200,230)}
for l in D['lines']:
    if not (X1-1<max(l['x1'],l['x2']) and min(l['x1'],l['x2'])<X2+1 and Y1-1<max(l['y1'],l['y2']) and min(l['y1'],l['y2'])<Y2+1): continue
    c=COL.get(l['net'],(150,150,160))
    a=255 if l['L']==1 else 150
    dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])], fill=c+(a,), width=max(2,int(l['w']*S)))
    mx,my=P((l['x1']+l['x2'])/2,(l['y1']+l['y2'])/2)
    if l['L']==2: dr.text((mx-8,my-5),'L2',font=fs,fill=(255,255,255,150))

for v in D['vias']:
    x,y=P(v['x'],v['y']); dr.ellipse([x-4,y-4,x+4,y+4], outline=(230,230,230,240), width=2)
for p in D['pads']:
    if not (X1<p['x']<X2 and Y1<p['y']<Y2): continue
    s=p.get('pad') or ['RECT',20,20,0]
    def mm(v):
        v=float(v); return v/U if v>12 else v
    if s[0] in ('ELLIPSE','OVAL'):
        rr=max(mm(s[1]),mm(s[2] if len(s)>2 else s[1]))/2
    else:
        rr=mm(s[1])/2
    x,y=P(p['x'],p['y'])
    if s[0] in ('ELLIPSE','OVAL'):
        dr.ellipse([x-rr*S,y-rr*S,x+rr*S,y+rr*S], fill=(200,175,120,235), outline=(255,240,180,255), width=1)
    else:
        hh=mm(s[2])/2
        dr.rectangle([x-rr*S,y-hh*S,x+rr*S,y+hh*S], fill=(200,175,120,235), outline=(255,240,180,255), width=1)
    lbl=p.get('c','')+'.'+str(p.get('n'))
    dr.text((x-10,y-rr*S-13), lbl, font=fs, fill=(255,255,255,240))
# 标注 ANT 路径长度
dr.text((6,6),'ANT total 9.69mm  (= lambda/303 @100MHz)',font=f,fill=(250,225,70,255))
dr.text((6,24),'red=GND  orange=+5V  yellow=ANT',font=fs,fill=(200,200,200,255))
img.save('work/rf_zoom.png')
print('ok', img.size)
