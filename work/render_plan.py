import json, sys, math
from PIL import Image, ImageDraw, ImageFont
P=json.load(open('work/silk_plan3.json',encoding='utf-8'))
G=json.load(open('work/geoY.json',encoding='utf-8'))['value']
X1,Y1,X2,Y2=[float(v) for v in sys.argv[1:5]]; S=float(sys.argv[5]); out=sys.argv[6]; MODE=sys.argv[7] if len(sys.argv)>7 else 'all'
W,H=int((X2-X1)*S),int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(10,14,18)); dr=ImageDraw.Draw(img,'RGBA')
Pxy=lambda x,y:((x-X1)*S,(Y2-y)*S)
def font(sz): return ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",max(7,int(sz)))
CW=0.62; U=39.3700787
for gx in range(int(X1),int(X2)+1): dr.line([Pxy(gx,Y1),Pxy(gx,Y2)],fill=(255,255,255,14))
for gy in range(int(Y1),int(Y2)+1): dr.line([Pxy(X1,gy),Pxy(X2,gy)],fill=(255,255,255,14))
COL={'+5V':(255,170,60),'GND':(110,190,255),'MONO':(255,110,190),'ANT':(255,225,80)}
# 铜层
for l in G['lines']:
    if l['L']!=1: continue
    if max(l['x1'],l['x2'])<X1 or min(l['x1'],l['x2'])>X2 or max(l['y1'],l['y2'])<Y1 or min(l['y1'],l['y2'])>Y2: continue
    c=COL.get(l['net'],(120,120,120))
    dr.line([Pxy(l['x1'],l['y1']),Pxy(l['x2'],l['y2'])],fill=c+(150,),width=max(1,int(l['w']*S)))
# 焊盘
for p in G['padList']:
    x,y=p['x'],p['y']
    if not(X1-1<=x<=X2+1 and Y1-1<=y<=Y2+1): continue
    pd=p['pad']; sh=pd[0]
    w,h=(pd[1]/U,pd[2]/U) if sh=='RECT' else (pd[2]/U,pd[2]/U)
    if w<0.05 or w>8: w=h=1.0
    c=COL.get(p['net'],(200,200,200))
    a=Pxy(x-w/2,y+h/2); b=Pxy(x+w/2,y-h/2)
    r=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
    dr.rectangle(r,outline=c+(255,),fill=c+(45 if p['L']==12 else 18,),width=2 if p['L']==12 else 1)
# 模块框
dr.rectangle([Pxy(74.128,28.275)[0],Pxy(74.128,28.275)[1],Pxy(92.128,7.275)[0],Pxy(92.128,7.275)[1]],outline=(255,80,80,160),width=2)
dr.rectangle([Pxy(69,6.5)[0],Pxy(69,6.5)[1],Pxy(73,2.5)[0],Pxy(73,2.5)[1]],outline=(255,200,80,160),width=2)  # C22 本体
dr.ellipse([Pxy(69,6.5)[0],Pxy(69,6.5)[1],Pxy(73,2.5)[0],Pxy(73,2.5)[1]],outline=(255,200,80,200),width=2)
def draw_texts(lst, layer, col):
    for it in lst:
        px,py=Pxy(it['x'],it['y'])
        w=CW*it['fs']*len(it['text'])+it['lw']; h=it['fs']
        f=font(max(8,it['fs']*S*1.15))
        bb=dr.textbbox((0,0),it['text'],font=f)
        dr.rectangle([px-w/2*S,py-h/2*S,px+w/2*S,py+h/2*S],outline=col+(120,),width=1)
        dr.text((px-(bb[2]-bb[0])/2,py-(bb[3]-bb[1])/2-bb[1]),it['text'],font=f,fill=col+(255,))
# 旧→新 全部用 plan
if MODE in ('all','top'):
    for it in P['top']: draw_texts([it],3,(255,255,255))
    for (t,x,y,fs,lw,rot) in P['fixTop']:
        draw_texts([{'text':t,'x':x,'y':y,'fs':fs,'lw':lw}],3,(255,235,150))
if MODE in ('all','bot'):
    for it in P['bottom']: draw_texts([it],4,(110,225,235))
    for (t,x,y,fs,lw,rot) in P['fixBottom']:
        draw_texts([{'text':t,'x':x,'y':y,'fs':fs,'lw':lw}],4,(120,200,255))
img.save(out); print(out,img.size)
