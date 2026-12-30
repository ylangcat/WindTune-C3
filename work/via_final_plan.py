# -*- coding: utf-8 -*-
import json, math
from PIL import Image, ImageDraw
M=39.3700787
v=json.load(open('audit6.json',encoding='utf-8'))['value']
cand=json.load(open('via_cand2.json'))  # (x,y,g,same,body,silk)
def findc(x,y):
    for c in cand:
        if abs(c[0]-x)<1e-6 and abs(c[1]-y)<1e-6: return c
    return None
key=[(84.0,47.0),(80.5,32.5),(86.0,31.5),(98.0,51.0),(73.0,20.5),(52.5,58.5),(52.5,39.5)]
for k in key:
    c=findc(*k); print('KEY',k,c)
existing=[(x['x']/M,x['y']/M) for x in v['vias'] if x['net']=='GND']
chosen=list(existing)
sel=[]
for k in key:
    c=findc(*k); sel.append(c); chosen.append(k)
ADD=7
for n in range(ADD):
    best=None; bs=-1
    for c in cand:
        if c[2]<1.0 or c[3]<0.3 or c[4]<0.5 or c[5]<0.4: continue
        dmin=min(math.hypot(c[0]-x,c[1]-y) for x,y in chosen)
        if dmin<5.0: continue
        score=dmin+0.2*min(c[2],3.0)
        if score>bs: bs=score; best=c
    if not best: print('no more'); break
    sel.append(best); chosen.append((best[0],best[1]))
    print('ADD%d'%(n+1), best)
# final audit: min spacing among new+existing, min clearance
allg=chosen
print('\nTOTAL GND vias after:',len(allg))
for c in sel: print('  (%.1f, %.1f) g=%.2f same=%.2f body=%.2f silk=%.2f'%c)
json.dump([{'x':c[0],'y':c[1]} for c in sel],open('via_final.json','w'))
# draw
SC=10; W,H=100*SC,70*SC
im=Image.new('RGB',(W,H),(16,9,9)); dr=ImageDraw.Draw(im)
def P(x,y): return (x*SC,(70-y)*SC)
for l in v['lines']:
    col=(150,55,55) if l['layer']==1 else (55,85,170)
    dr.line([P(l['x1']/M,l['y1']/M),P(l['x2']/M,l['y2']/M)],fill=col,width=max(1,int(l['w']/M*SC)))
for p in v['pads']:
    x,y=p['x']/M,p['y']/M; sh=p['pad'][0]; w,h=p['pad'][1]/M*SC,p['pad'][2]/M*SC
    if (p.get('rot') or 0) in (90,270): w,h=h,w
    if sh in ('ELLIPSE','OVAL'): dr.ellipse([x*SC-w/2,(70-y)*SC-h/2,x*SC+w/2,(70-y)*SC+h/2],fill=(205,165,80))
    else: dr.rectangle([x*SC-w/2,(70-y)*SC-h/2,x*SC+w/2,(70-y)*SC+h/2],fill=(205,165,80))
for x in v['vias']:
    cx,cy=P(x['x']/M,x['y']/M); r=max(2,x['d']/M*SC/2)
    dr.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(170,170,170))
for c in sel:
    cx,cy=P(c[0],c[1]); r=3.4
    dr.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(80,255,120),outline=(255,255,255))
im.save('via_final_plan.png'); print('saved via_final_plan.png')
