import json, sys
from PIL import Image, ImageDraw, ImageFont
G=json.load(open('work/geoFinal.json',encoding='utf-8'))['value']; U=39.3700787
X1,Y1,X2,Y2=[float(v) for v in sys.argv[1:5]]; S=float(sys.argv[5]); out=sys.argv[6]
mode=sys.argv[7] if len(sys.argv)>7 else 'all'
W,H=int((X2-X1)*S),int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(12,16,20)); dr=ImageDraw.Draw(img,'RGBA')
Pxy=lambda x,y:((x-X1)*S,(Y2-y)*S)
CW=0.62
COL={'+5V':(255,170,60),'GND':(110,190,255),'MONO':(255,110,190),'ANT':(255,225,80),
 'SPK_L+':(140,255,140),'SPK_L-':(100,230,170),'SPK_R+':(210,255,130),'SPK_R-':(255,225,130)}
for gx in range(int(X1),int(X2)+1): dr.line([Pxy(gx,Y1),Pxy(gx,Y2)],fill=(255,255,255,14))
for gy in range(int(Y1),int(Y2)+1): dr.line([Pxy(X1,gy),Pxy(X2,gy)],fill=(255,255,255,14))
if mode!='silkonly':
    for l in G['lines']:
        if l['L']!=1: continue
        if max(l['x1'],l['x2'])<X1 or min(l['x1'],l['x2'])>X2 or max(l['y1'],l['y2'])<Y1 or min(l['y1'],l['y2'])>Y2: continue
        c=COL.get(l['net'],(120,120,120))
        dr.line([Pxy(l['x1'],l['y1']),Pxy(l['x2'],l['y2'])],fill=c+(150,),width=max(1,int(l['w']*S)))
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
    if X1<=74.128<=X2:
        dr.rectangle([Pxy(74.128,28.275)[0],Pxy(74.128,28.275)[1],Pxy(92.128,7.275)[0],Pxy(92.128,7.275)[1]],outline=(255,80,80,170),width=2)
    if X1<=69<=X2 and Y1<=2.5<=Y2:
        dr.ellipse([Pxy(69,6.5)[0],Pxy(69,6.5)[1],Pxy(73,2.5)[0],Pxy(73,2.5)[1]],outline=(255,205,90,200),width=2)
def dt(s,col):
    px,py=Pxy(s['x'],s['y']); fs=0.70
    w=CW*fs*len(s['t'])+0.1; h=fs
    f=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",max(8,int(0.72*S)))
    bb=dr.textbbox((0,0),s['t'],font=f)
    dr.text((px-(bb[2]-bb[0])/2,py-(bb[3]-bb[1])/2-bb[1]),s['t'],font=f,fill=col+(255,))
for s in G['strs']:
    if not(X1-1<=s['x']<=X2+1 and Y1-1<=s['y']<=Y2+1): continue
    if mode in ('all','top') and s['L']==3: dt(s,(255,255,255))
    if mode in ('all','bot') and s['L']==4: dt(s,(120,225,240))
img.save(out); print(out,img.size)
