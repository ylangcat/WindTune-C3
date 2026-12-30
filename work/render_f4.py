import json,sys,math
from PIL import Image, ImageDraw, ImageFont
G=json.load(open('FINAL2.json',encoding='utf-8'))['value']; U=39.3700787
X1,Y1,X2,Y2=[float(v) for v in sys.argv[1:5]]; S=float(sys.argv[5]); out=sys.argv[6]
W,H=int((X2-X1)*S),int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(10,22,40)); dr=ImageDraw.Draw(img,'RGBA')
P=lambda x,y:((x-X1)*S,(Y2-y)*S)
COL={'+5V':(230,70,55),'GND':(80,140,200),'MONO':(230,90,180),'ANT':(255,215,60),
 'SPK_L+':(70,200,120),'SPK_L-':(60,170,130),'SPK_R+':(170,210,80),'SPK_R-':(230,170,90),
 'VSYS':(240,130,50),'VBAT':(240,110,40),'VBAT_PROT':(240,110,40),'D_SW':(240,150,50),'BAT_NEG':(200,120,150),
 '+3V3':(190,120,240)}
for gx in range(int(X1),int(X2)+1): dr.line([P(gx,Y1),P(gx,Y2)],fill=(255,255,255,12))
for gy in range(int(Y1),int(Y2)+1): dr.line([P(X1,gy),P(X2,gy)],fill=(255,255,255,12))
for r in G['regions']:
    arr=r['poly']; pts=[];i=0
    while i<len(arr):
        if arr[i]=='L': i+=1; continue
        pts.append(P(arr[i]/U,arr[i+1]/U)); i+=2
    if pts: dr.polygon(pts,fill=(255,80,80,40)); dr.line(pts+[pts[0]],fill=(255,90,90,220),width=2)
for l in G['lines']:
    if max(l['x1'],l['x2'])<X1 or min(l['x1'],l['x2'])>X2 or max(l['y1'],l['y2'])<Y1 or min(l['y1'],l['y2'])>Y2: continue
    c=COL.get(l['net'],(150,160,160))
    if l['L']==1: dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=c+(220,),width=max(1,int(l['w']*S)))
    else: dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=(c[0],c[1],c[2],130),width=max(1,int(l['w']*S)))
for v in G['vias']:
    if X1<v['x']<X2 and Y1<v['y']<Y2:
        r=v['d']/2*S; px,py=P(v['x'],v['y']); dr.ellipse([px-r,py-r,px+r,py+r],outline=(230,230,230,230),fill=(70,70,70,200),width=1)
for p in G['pads']:
    if not(X1-1<p['x']<X2+1 and Y1-1<p['y']<Y2+1): continue
    pd=p['pad']; sh=pd[0]
    if sh=='RECT': w,h=pd[1]/U,pd[2]/U
    else: w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
    if w<0.05: continue
    c={'GND':(80,140,200),'ANT':(255,215,60)}.get(p['net'],COL.get(p['net'],(190,190,190)))
    a=P(p['x']-w/2,p['y']+h/2); b=P(p['x']+w/2,p['y']-h/2); box=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
    if sh=='RECT': dr.rectangle(box,outline=c+(255,),fill=c+(70 if p['L']==12 else 40,),width=1)
    else: dr.ellipse(box,outline=c+(255,),fill=c+(70 if p['L']==12 else 40,),width=1)
def text(t,x,y,fs,col,al='center'):
    f=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",max(8,int(fs*S*1.18)))
    bb=dr.textbbox((0,0),t,font=f); w=bb[2]-bb[0]; h=bb[3]-bb[1]; px,py=P(x,y)
    if al=='center': dr.text((px-w/2-bb[0],py-h/2-bb[1]),t,font=f,fill=col+(255,))
    else: dr.text((px-bb[0],py-h/2-bb[1]),t,font=f,fill=col+(255,))
for c in G['comps']:
    da=c['da']
    if da and X1-1<da['x']<X2+1 and Y1-1<da['y']<Y2+1: text(c['d'],da['x'],da['y'],da['fs'],(250,245,160))
for s in G['strs']:
    if s['L']==3 and X1-1<s['x']<X2+1 and Y1-1<s['y']<Y2+1: text(s['t'],s['x'],s['y'],s['fs'],(240,240,240))
    if s['L']==4 and X1-1<s['x']<X2+1 and Y1-1<s['y']<Y2+1: text(s['t'],s['x'],s['y'],s['fs'],(120,225,240))
dr.text((6,4),'x %.0f..%.0f y %.0f..%.0f  (grid 10mm)'%(X1,X2,Y1,Y2),font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",12),fill=(220,220,220))
img.save(out); print(out,img.size)
