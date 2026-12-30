import json, sys
from PIL import Image, ImageDraw, ImageFont
src='work/geo6.json'
D=json.load(open(src,encoding='utf-8'))['value']
X1,Y1,X2,Y2 = 64.0, 3.0, 99.0, 19.0
S=42.0
W,H=int((X2-X1)*S), int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(12,18,14)); dr=ImageDraw.Draw(img,'RGBA')
def P(x,y): return ((x-X1)*S,(Y2-y)*S)
f=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",13)
fs=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",11)
for gx in range(int(X1),int(X2)+1): dr.line([P(gx,Y1),P(gx,Y2)],fill=(255,255,255,16))
for gy in range(int(Y1),int(Y2)+1): dr.line([P(X1,gy),P(X2,gy)],fill=(255,255,255,16))
COL={'+5V':(255,168,50),'GND':(90,190,255),'MONO':(255,90,180),
     'PAM_L':(150,255,120),'PAM_R':(180,140,255),'AUDIO_L':(255,235,110),'AUDIO_R':(110,240,255)}
def box(x1,y1,x2,y2,c,w=1):
    a=P(x1,y2); b=P(x2,y1)
    x0,x3=min(a[0],b[0]),max(a[0],b[0]); y0,y3=min(a[1],b[1]),max(a[1],b[1])
    dr.rectangle([x0,y0,x3,y3],outline=c,width=w)
def txt(x,y,s,c,ft=None): dr.text(P(x,y),s,font=ft or fs,fill=c)
# 模块轮廓
cx,cy,Wd,Hd=83.13,17.775,18.0,21.0
xl,xr,yt,yb=cx-Wd/2,cx+Wd/2,cy+Hd/2,cy-Hd/2
box(xl,yt,xr,yb,(255,70,70,220),2)
dr.rectangle([P(xl,yt)[0],P(xl,yt)[1],P(xr,yb)[0],P(xr,yb)[1]],fill=(255,60,60,26))
txt(xl+0.3,yb-0.9,'MODULE 18x21mm  (no parts under)',(255,110,110,255),f)
# 焊盘
for p in D['pads']:
    x,y=p['x'],p['y']
    if not(X1<=x<=X2 and Y1<=y<=Y2): continue
    pd=p.get('pad') or ['ELLIPSE',0,0]; sh,a,b=pd[0],pd[1],pd[2]
    w,h=(a/39.37,b/39.37) if sh=='RECT' else (b/39.37,b/39.37)
    if not(0.1<w<6): w=h=1.2
    if sh=='RECT': w,h=a/39.37,b/39.37
    c=COL.get(p['net'],(190,190,190))
    a1=P(x-w/2,y-h/2); b1=P(x+w/2,y+h/2)
    r=[min(a1[0],b1[0]),min(a1[1],b1[1]),max(a1[0],b1[0]),max(a1[1],b1[1])]
    dr.ellipse(r,outline=c+(255,),width=2 if p.get('L')==12 else 1)
    if p.get('L')==12: dr.ellipse([r[0]+4,r[1]+4,r[2]-4,r[3]-4],fill=c+(60,))
# 走线
for l in D['lines']:
    c=COL.get(l['net'],(140,140,140)); w=max(2,int(l['w']*S))
    a=P(l['x1'],l['y1']); b=P(l['x2'],l['y2'])
    dr.line([a,b],fill=c+(235 if l['L']==1 else 60,),width=w)
for v in D['vias']:
    c=COL.get(v['net'],(200,200,200))
    a=P(v['x']-0.3,v['y']-0.3); b=P(v['x']+0.3,v['y']+0.3)
    r=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
    dr.ellipse(r,fill=c+(110,),outline=c+(255,))
# 标注：可用空区 / 被堵的 2.9mm
box(66.0,8.1,74.1,11.0,(80,255,120,230),2)
txt(66.2,11.15,'FREE 8.0 x 2.9mm  (only spot for R+C)',(120,255,150,255))
box(77.55,5.45,80.55,7.0,(255,210,60,230),2)
txt(77.0,7.02,'only 2.9mm',(255,215,90,255))
txt(76.0,5.30,'C22 bulk',(255,140,90,255))
txt(81.1,5.30,'5V cap',(255,168,50,255))
# 当前 R9/R10 位置
box(93.9,11.9,96.1,17.1,(255,90,180,230),2)
txt(94.2,17.2,'R9/R10 here now',(255,120,200,255))
txt(X1+0.2,Y2-0.7,'x 64..99  y 3..19   S=42px/mm    1mm grid',(230,230,230,240),f)
img.save('work/audio_space.png'); print('ok',img.size)
