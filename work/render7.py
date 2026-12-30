# -*- coding: utf-8 -*-
import json, math, sys
from PIL import Image, ImageDraw
M=39.3700787
v=json.load(open('dump7.json',encoding='utf-8'))['value']
SC=float(sys.argv[1]); X1,Y1,X2,Y2=map(float,sys.argv[2:6]); OUT=sys.argv[6]
W,H=int((X2-X1)*SC),int((Y2-Y1)*SC)
im=Image.new('RGB',(W,H),(16,10,10)); dr=ImageDraw.Draw(im)
def P(x,y): return ((x-X1)*SC,(Y2-y)*SC)
def rectm(x1,y1,x2,y2,**kw):
    dr.rectangle([(x1-X1)*SC,(Y2-y2)*SC,(x2-X1)*SC,(Y2-y1)*SC],**kw)
# lines
for l in v['lines']:
    col=(200,70,70) if l['layer']==1 else (70,110,210)
    dr.line([P(l['x1']/M,l['y1']/M),P(l['x2']/M,l['y2']/M)],fill=col,width=max(1,int(l['w']/M*SC)))
# pads
for p in v['pads']:
    x,y=p['x']/M,p['y']/M; sh=p['pad'][0]; w,h=p['pad'][1]/M,p['pad'][2]/M; rot=p.get('rot') or 0
    if rot in (90,270): w,h=h,w
    if sh in ('ELLIPSE','OVAL'):
        dr.ellipse([(x-X1-w/2)*SC,(Y2-y-h/2)*SC,(x-X1+w/2)*SC,(Y2-y+h/2)*SC],fill=(215,170,80),outline=(255,235,170))
    else:
        dr.rectangle([(x-X1-w/2)*SC,(Y2-y-h/2)*SC,(x-X1+w/2)*SC,(Y2-y+h/2)*SC],fill=(215,170,80),outline=(255,235,170))
    if p.get('hole'):
        hr=p['hole'][1]/M/2
        dr.ellipse([(x-X1-hr)*SC,(Y2-y-hr)*SC,(x-X1+hr)*SC,(Y2-y+hr)*SC],fill=(20,20,20))
# vias
for vv in v['vias']:
    x,y=vv['x']/M,vv['y']/M; r=vv['d']/M/2
    dr.ellipse([(x-X1-r)*SC,(Y2-y-r)*SC,(x-X1+r)*SC,(Y2-y+r)*SC],fill=(180,180,180),outline=(60,60,60))
# comps body boxes
for c in v['comps']:
    cx,cy=c['x']/M,c['y']/M
    xs=[p['x']/M for p in c['pins'] if p['x']]; ys=[p['y']/M for p in c['pins'] if p['y']]
    if not xs: continue
    x1,x2,y1,y2=min(xs),max(xs),min(ys),max(ys)
    pad=0.55
    rectm(x1-pad,y1-pad,x2+pad,y2+pad,outline=(90,255,140),width=1)
    dr.text(((cx-X1)*SC-8,(Y2-cy)*SC-5),c['d'],fill=(140,255,180))
# strings (layer3 only)
for s in v['strs']:
    if s.get('layer',s.get('L'))!=3: continue
    x,y=s['x']/M,s['y']/M
    if X1-2<=x<=X2 and Y1-2<=y<=Y2:
        dr.text(((x-X1)*SC,(Y2-y)*SC-s['fs']/M*SC),s['t'][:24],fill=(240,215,90))
# grid
for gx in range(int(X1),int(X2)+1):
    if gx%5==0:
        dr.line([((gx-X1)*SC,0),((gx-X1)*SC,H)],fill=(55,55,55)); dr.text(((gx-X1)*SC+2,2),str(gx),fill=(130,130,130))
for gy in range(int(Y1),int(Y2)+1):
    if gy%5==0:
        dr.line([(0,(Y2-gy)*SC),(W,(Y2-gy)*SC)],fill=(55,55,55)); dr.text((2,(Y2-gy)*SC+1),str(gy),fill=(130,130,130))
im.save(OUT); print(OUT,im.size)
