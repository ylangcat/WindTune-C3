# -*- coding: utf-8 -*-
"""Plan GND stitching vias: find free spots away from copper, part bodies, edges, existing vias."""
import json, math, sys
from collections import defaultdict
M=39.3700787
v=json.load(open('audit6.json',encoding='utf-8'))['value']
BW,BH,R=100.0,70.0,3.0
pads=[]
for p in v['pads']:
    sh=p['pad'][0]; rot=p.get('rot') or 0
    pads.append(dict(n=str(p['n']),net=p['net'],x=p['x']/M,y=p['y']/M,w=p['pad'][1]/M,h=p['pad'][2]/M,sh=sh,rot=rot,L=p['layer']))
lines=[dict(net=l['net'],L=l['layer'],x1=l['x1']/M,y1=l['y1']/M,x2=l['x2']/M,y2=l['y2']/M,w=l['w']/M) for l in v['lines']]
vias=[dict(net=x['net'],x=x['x']/M,y=x['y']/M,d=x['d']/M,hole=x['hole']/M) for x in v['vias']]
comps=[]
for c in v['comps']:
    xs=[p['x']/M for p in c['pins'] if p['x']]; ys=[p['y']/M for p in c['pins'] if p['y']]
    comps.append(dict(d=c['d'],x1=min(xs),x2=max(xs),y1=min(ys),y2=max(ys)))
# U3 module body (orphan pads: 5 pads at y=8.385 x 75.0..91.25, 4 at y=27.175 x75.3..90.94) -> bbox with margin
comps.append(dict(d='U3',x1=73.5,x2=92.7,y1=7.0,y2=28.6))
# keep big picture art? not considered (silkscreen only)
def seg_dist(ax,ay,bx,by,px,py):
    dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L2))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
def pad_dist(p,x,y):
    dx,dy=x-p['x'],y-p['y']; w,h=p['w'],p['h']
    if p['sh'] in ('ELLIPSE','OVAL'):
        return max(0.0, math.hypot(dx,dy)-max(w,h)/2)
    if p['rot'] in (90,270): w,h=h,w
    ddx=max(0,abs(dx)-w/2); ddy=max(0,abs(dy)-h/2)
    return math.hypot(ddx,ddy)
def in_board(x,y,margin):
    if x<margin or x>BW-margin or y<margin or y>BH-margin: return False
    # rounded corners radius R
    cx=min(max(x,R),BW-R); cy=min(max(y,R),BH-R)
    # distance to corner center
    if (x<R or x>BW-R) and (y<R or y>BH-R):
        if math.hypot(x-cx,y-cy) > R-margin: return False
    return True
def body_dist(x,y):
    best=1e9
    for c in comps:
        dx=max(c['x1']-x,0,x-c['x2']); dy=max(c['y1']-y,0,y-c['y2'])
        best=min(best, math.hypot(dx,dy))
    return best
def copper_clear(x,y,via_r=0.305):
    """min gap from via edge to any non-GND copper (both layers), and to GND pads/other vias"""
    g=1e9; gsame=1e9
    for p in pads:
        d=pad_dist(p,x,y)
        if p['net']=='GND': gsame=min(gsame,d-via_r)
        else: g=min(g,d-via_r)
    for l in lines:
        d=seg_dist(l['x1'],l['y1'],l['x2'],l['y2'],x,y)-l['w']/2
        if l['net']=='GND': gsame=min(gsame,d-via_r)
        else: g=min(g,d-via_r)
    for vv in vias:
        d=math.hypot(vv['x']-x,vv['y']-y)-vv['d']/2
        if vv['net']=='GND': gsame=min(gsame,d-via_r)
        else: g=min(g,d-via_r)
    return g,gsame
if __name__=='__main__':
    cand=[]
    for ix in range(0,201):
        for iy in range(0,141):
            x=ix*0.5; y=iy*0.5
            if not in_board(x,y,1.8): continue
            bd=body_dist(x,y)
            if bd<0.35: continue
            g,same=copper_clear(x,y)
            if g<0.75: continue
            cand.append((x,y,round(g,2),round(same,2),round(bd,2)))
    print('free grid points:',len(cand))
    # print coarse map
    grid=[[' ']*101 for _ in range(35)]
    cs=set((round(c[0]*2),round(c[1]*2)) for c in cand)
    for ix in range(0,200,2):
        for iy in range(0,140,2):
            if (ix,iy) in cs:
                # mark
                pass
    # coarse map 1 char per 1mm x 1mm using any candidate
    lines_out=[]
    for gy in range(69,-1,-1):
        row=''
        for gx in range(0,100):
            cells=[(gx*2+dx,gy*2+dy) for dx in (0,1) for dy in (0,1)]
            ok=any(c in cs for c in cells)
            row+=('.' if ok else '#')
        lines_out.append(row)
    print('\n'.join(lines_out))
    json.dump(cand,open('via_cand.json','w'))
