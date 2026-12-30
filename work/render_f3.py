import json, sys
from PIL import Image, ImageDraw, ImageFont
G=json.load(open('NEWGEO4.json',encoding='utf-8'))['value']; U=39.3700787
X1,Y1,X2,Y2=[float(v) for v in sys.argv[1:5]]; S=float(sys.argv[5]); out=sys.argv[6]
mode=sys.argv[7] if len(sys.argv)>7 else 'all'
W,H=int((X2-X1)*S),int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(10,22,40)); dr=ImageDraw.Draw(img,'RGBA')
P=lambda x,y:((x-X1)*S,(Y2-y)*S)
COL={'+5V':(220,60,50),'GND':(90,130,170),'MONO':(230,90,160),'ANT':(255,210,60),
 'SPK_L+':(70,200,110),'SPK_L-':(60,170,130),'SPK_R+':(170,210,80),'SPK_R-':(230,170,90),'RGB_DIN':(160,120,220),'RGB_1A':(160,120,220),'RGB_DATA':(160,120,220)}
for gx in range(int(X1),int(X2)+1): dr.line([P(gx,Y1),P(gx,Y2)],fill=(255,255,255,14))
for gy in range(int(Y1),int(Y2)+1): dr.line([P(X1,gy),P(X2,gy)],fill=(255,255,255,14))
if mode in ('all','copper'):
    for l in G['lines']:
        if l['L']!=1: continue
        if max(l['x1'],l['x2'])<X1 or min(l['x1'],l['x2'])>X2 or max(l['y1'],l['y2'])<Y1 or min(l['y1'],l['y2'])>Y2: continue
        c=COL.get(l['net'],(140,140,140)); w=max(1,int(l['w']*S))
        dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=c+(215,),width=w)
    for p in G['pads']:
        x,y=p['x'],p['y']
        if not(X1-1<=x<=X2+1 and Y1-1<=y<=Y2+1): continue
        pd=p['pad']; sh=pd[0]
        if sh=='RECT': w,h=pd[1]/U,pd[2]/U
        else: w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
        if w<0.05 or w>8: w=h=1.0
        c=COL.get(p['net'],(190,190,190))
        a=P(x-w/2,y+h/2); b=P(x+w/2,y-h/2)
        r=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
        dr.rectangle(r,outline=c+(255,),fill=c+(60 if p['L']==12 else 30,),width=2 if p['L']==12 else 1)
    # keepout regions
    for r in G['regions']:
        pts=r['poly']['polygon']; xy=[]; i=0
        while i+2<len(pts):
            xy.append(P(pts[i]/U,pts[i+1]/U)); i+=3
        if xy: dr.polygon(xy,outline=(255,90,90,200))
    # module outline
    if X1<92.2 and X2>74 and Y1<28.4 and Y2>7.2:
        dr.rectangle([P(74.128,28.275),P(92.128,7.275)],outline=(255,210,60,230),width=2)
def text(t,x,y,fs,col,S):
    f=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",max(9,int(fs*S*1.18)))
    bb=dr.textbbox((0,0),t,font=f); w=bb[2]-bb[0]; h=bb[3]-bb[1]
    px,py=P(x,y); dr.text((px-w/2-bb[0],py-h/2-bb[1]),t,font=f,fill=col+(255,))
if mode in ('all','silk'):
    for c in G['comps']:
        da=c['da']; x,y=da['x'],da['y']
        if X1-1<=x<=X2+1 and Y1-1<=y<=Y2+1: text(c['d'],x,y,da['fs'],(250,245,160),S)
    for s in G['strs']:
        x,y=s['x'],s['y']
        if not(X1-1<=x<=X2+1 and Y1-1<=y<=Y2+1): continue
        text(s['t'],x,y,s['fs'],(255,255,255) if s['L']==3 else (120,225,240),S)
dr.text((6,4),'x %.1f..%.1f y %.1f..%.1f S=%.0f'%(X1,X2,Y1,Y2,S),font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",12),fill=(230,230,230))
img.save(out); print(out,img.size)
