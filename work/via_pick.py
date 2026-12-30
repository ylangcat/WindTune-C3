# -*- coding: utf-8 -*-
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
import via_plan as vp
M=39.3700787
v=json.load(open('audit6.json',encoding='utf-8'))['value']
strs=[]
for s in v['strs']:
    t=s['t'] or ''
    fs=s['fs']/M
    w=sum(fs*(1.0 if ord(ch)>0x2E80 else 0.62) for ch in t)
    strs.append((s['x']/M, s['y']/M, s['x']/M+w, s['y']/M+fs*1.1))
def silk_dist(x,y):
    best=1e9
    for (x1,y1,x2,y2) in strs:
        dx=max(x1-x,0,x-x2); dy=max(y1-y,0,y-y2)
        best=min(best, math.hypot(dx,dy))
    return best
base=[]
for ix in range(0,201):
    for iy in range(0,141):
        x=ix*0.5; y=iy*0.5
        if not vp.in_board(x,y,1.8): continue
        bdd=vp.body_dist(x,y)
        if bdd<0.35: continue
        g,same=vp.copper_clear(x,y)
        if g<0.75: continue
        base.append((x,y,g,same,bdd))
print('base free points',len(base))
cand=[]
for (x,y,g,same,bd) in base:
    sd=silk_dist(x,y)
    if sd<0.45: continue
    cand.append((x,y,g,same,bd,sd))
print('cand after silk filter',len(cand))
existing=[(x['x']/M,x['y']/M) for x in v['vias'] if x['net']=='GND']
chosen=list(existing)
N=int(sys.argv[1]) if len(sys.argv)>1 else 12
picked=[]
for k in range(N):
    best=None; bd=-1
    for (x,y,g,same,bd_,sd) in cand:
        dmin=min(math.hypot(x-cx,y-cy) for cx,cy in chosen)
        # prefer clearance too: score = dmin + small*g
        score=dmin+0.15*min(g,2.0)
        if score>bd: bd=score; best=(x,y,g,same,bd_,sd,dmin)
    picked.append(best); chosen.append((best[0],best[1]))
    print(k+1,'(%.1f, %.1f) g=%.2f same=%.2f body=%.2f silk=%.2f dmin=%.2f'%best)
json.dump([{'x':p[0],'y':p[1]} for p in picked],open('via_picked.json','w'))
# draw map
SC=10; W,H=int(100*SC),int(70*SC)
im=Image.new('RGB',(W,H),(18,10,10)); dr=ImageDraw.Draw(im)
def P(x,y): return (x*SC,(70-y)*SC)
for l in v['lines']:
    col=(160,60,60) if l['layer']==1 else (60,90,180)
    dr.line([P(l['x1']/M,l['y1']/M),P(l['x2']/M,l['y2']/M)],fill=col,width=max(1,int(l['w']/M*SC)))
for p in v['pads']:
    x,y=p['x']/M,p['y']/M; sh=p['pad'][0]; w,h=p['pad'][1]/M*SC,p['pad'][2]/M*SC
    if (p.get('rot') or 0) in (90,270): w,h=h,w
    if sh in ('ELLIPSE','OVAL'): dr.ellipse([x*SC-w/2,(70-y)*SC-h/2,x*SC+w/2,(70-y)*SC+h/2],fill=(205,165,80))
    else: dr.rectangle([x*SC-w/2,(70-y)*SC-h/2,x*SC+w/2,(70-y)*SC+h/2],fill=(205,165,80))
for x in v['vias']:
    cx,cy=P(x['x']/M,x['y']/M); r=max(2,x['d']/M*SC/2)
    dr.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(150,150,150))
for (x,y) in chosen:
    cx,cy=P(x,y); r=3.2
    dr.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,0))
dr.rectangle([0,0,W-1,H-1],outline=(255,255,255))
im.save('via_plan.png'); print('saved via_plan.png')
