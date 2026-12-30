# -*- coding: utf-8 -*-
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
M=39.3700787
d3=json.load(open('dump3.json',encoding='utf-8'))['value']
d4=json.load(open('dump4.json',encoding='utf-8'))['value']
SC=float(sys.argv[1]) if len(sys.argv)>1 else 12.0
X1=int(sys.argv[2]) if len(sys.argv)>2 else 0
Y1=int(sys.argv[3]) if len(sys.argv)>3 else 0
X2=int(sys.argv[4]) if len(sys.argv)>4 else 100
Y2=int(sys.argv[5]) if len(sys.argv)>5 else 70
OUT=sys.argv[6] if len(sys.argv)>6 else 'map.png'
W,H=int((X2-X1)*SC),int((Y2-Y1)*SC)
im=Image.new('RGB',(W,H),(14,8,8)); dr=ImageDraw.Draw(im)
def P(x,y): return ((x/M-X1)*SC, (Y2-y/M)*SC)
def rect_mm(x1,y1,x2,y2,fill,outline=None,w=1):
    # y in mm EDA coords
    a=((x1-X1)*SC,(Y2-y2)*SC); b=((x2-X1)*SC,(Y2-y1)*SC)
    dr.rectangle([a[0],a[1],b[0],b[1]],fill=fill,outline=outline,width=w)
# pours outline
for p in d3['pours']:
    pass
# keepout
for r in []:
    poly=json.loads(r['complexPolygon'])['polygon']
    pts=[]; i=0
    while i<len(poly):
        t=poly[i]
        if isinstance(t,(int,float)):
            i+=2; continue
        if t=='L':
            pts.append((poly[i+1]/M,poly[i+2]/M)); i+=3
        elif t=='ARC':
            # skip approx
            pts.append((poly[i+1]/M,poly[i+2]/M)); i+=7
        else:
            i+=1
    if pts:
        dr.polygon([P(x*M,y*M) for x,y in pts],outline=(0,200,120),width=1)
# tracks
for l in d3['lines']:
    col=(150,40,40) if l['layer']==1 else (40,70,160)
    w=max(1,int(l['w']/M*SC))
    dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=col,width=w)
# pads
for p in d4['pads']:
    x,y=p['x'],p['y']; pd=p['pad']; sh=pd[0]; w,h=pd[1]/M,pd[2]/M
    rot=(p.get('rot') or 0)
    cx,cy=P(x,y)
    if rot in (0,90,180,270):
        if rot in (90,270): w,h=h,w
        dr.rectangle([cx-w/2*SC,cy-h/2*SC,cx+w/2*SC,cy+h/2*SC],fill=(205,160,60),outline=(255,230,150))
    else:
        dr.ellipse([cx-w/2*SC,cy-h/2*SC,cx+w/2*SC,cy+h/2*SC],fill=(205,160,60),outline=(255,230,150))
# vias
for v in d3['vias']:
    cx,cy=P(v['x'],v['y']); rr=max(1.5,v['d']/M*SC/2)
    dr.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=(170,170,170),outline=(90,90,90))
# comps labels + body bbox from pins
try:
    import b26
    BODY=b26.BODY
except Exception:
    BODY={}
for c in d3['comps']:
    cx,cy=c['x']/M,c['y']/M
    xs=[p['x']/M for p in c['pins']]; ys=[p['y']/M for p in c['pins']]
    bx1,bx2,by1,by2=min(xs),max(xs),min(ys),max(ys)
    hx,hy=BODY.get(c['d'],(3,3))
    x1,x2,y1,y2=cx-hx,cx+hx,cy-hy,cy+hy
    dr.rectangle([(x1-X1)*SC,(Y2-y2)*SC,(x2-X1)*SC,(Y2-y1)*SC],outline=(230,60,60),width=1)
    dr.text(((cx-X1)*SC-10,(Y2-cy)*SC-4),c['d'],fill=(255,255,255))
# silk strings
for s in d3['strs']:
    if s['layer']!=3: continue
    x,y=s['x']/M,s['y']/M
    if X1<=x<=X2 and Y1<=y<=Y2:
        dr.text(((x-X1)*SC,(Y2-y)*SC-s['fs']/M*SC),s['t'][:22],fill=(255,210,60))
# grid
for gx in range(X1,X2+1):
    if gx%5==0:
        dr.line([((gx-X1)*SC,0),((gx-X1)*SC,H)],fill=(50,50,50),width=1); dr.text(((gx-X1)*SC+2,2),str(gx),fill=(120,120,120))
for gy in range(Y1,Y2+1):
    if gy%5==0:
        dr.line([(0,(Y2-gy)*SC),(W,(Y2-gy)*SC)],fill=(50,50,50),width=1); dr.text((2,(Y2-gy)*SC+1),str(gy),fill=(120,120,120))
im.save(OUT); print(OUT,im.size)
