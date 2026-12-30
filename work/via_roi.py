# -*- coding: utf-8 -*-
import json, math
import via_plan as vp
M=39.3700787
v=json.load(open('audit6.json',encoding='utf-8'))['value']
# parse keepout polygon (mil -> mm)
d=json.load(open('reg_now.json',encoding='utf-8'))['value'][0]
poly=d['complexPolygon']['polygon']
pts=[]; i=0
# format: pairs of numbers with optional command letters
while i<len(poly):
    t=poly[i]
    if isinstance(t,(int,float)):
        if i+1<len(poly) and isinstance(poly[i+1],(int,float)):
            pts.append((t/M,poly[i+1]/M)); i+=2
        else: i+=1
    else: i+=1
print('keepout pts',len(pts),'bbox',round(min(p[0] for p in pts),2),round(min(p[1] for p in pts),2),round(max(p[0] for p in pts),2),round(max(p[1] for p in pts),2))
def in_poly(x,y,pts):
    inside=False; n=len(pts)
    for i in range(n):
        x1,y1=pts[i]; x2,y2=pts[(i+1)%n]
        if ((y1>y)!=(y2>y)) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: inside=not inside
    return inside
strs=[]
for s in v['strs']:
    t=s['t'] or ''; fs=s['fs']/M
    w=sum(fs*(1.0 if ord(ch)>0x2E80 else 0.62) for ch in t)
    strs.append((s['x']/M,s['y']/M,s['x']/M+w,s['y']/M+fs*1.1))
def silk_dist(x,y):
    best=1e9
    for (x1,y1,x2,y2) in strs:
        dx=max(x1-x,0,x-x2); dy=max(y1-y,0,y-y2); best=min(best,math.hypot(dx,dy))
    return best
cand=[]
for ix in range(0,201):
    for iy in range(0,141):
        x=ix*0.5; y=iy*0.5
        if not vp.in_board(x,y,1.8): continue
        if in_poly(x,y,pts): continue
        bd=vp.body_dist(x,y)
        if bd<0.35: continue
        g,same=vp.copper_clear(x,y)
        if g<0.75 or same<0.25: continue
        sd=silk_dist(x,y)
        cand.append((x,y,round(g,2),round(same,2),round(bd,2),round(sd,2)))
print('cand',len(cand))
json.dump(cand,open('via_cand2.json','w'))
regions={
 'A 天线/J3 周边':(84,98.5,32,52),
 'B U2 周边':(70,90,28,47),
 'C U3 周边':(66,99,2,32),
 'D U1 周边':(42,70,37,60),
 'E 编码器区':(36,74,2,24),
 'F 电源区':(0,42,18,50),
 'G 上边':(0,100,66,70),
 'H 下边':(0,100,0,4),
 'I 左边':(0,4,0,70),
 'J 右边':(96,100,0,70),
 'K 中部空区':(20,70,25,65),
}
for name,(x1,x2,y1,y2) in regions.items():
    rs=[c for c in cand if x1<=c[0]<=x2 and y1<=c[1]<=y2]
    rs.sort(key=lambda c:-c[2])
    print('\n==',name,'n=',len(rs))
    # dedupe by 3mm
    out=[]
    for c in rs:
        if all(math.hypot(c[0]-o[0],c[1]-o[1])>3 for o in out): out.append(c)
        if len(out)>=6: break
    for c in out: print('   (%.1f, %.1f) g=%.2f same=%.2f body=%.2f silk=%.2f'%c)
