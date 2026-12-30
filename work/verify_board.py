# -*- coding: utf-8 -*-
"""Whole-board electrical/geometry audit on current dumps (mm)."""
import json, math
from collections import defaultdict
M=39.3700787
d3=json.load(open('dump3.json',encoding='utf-8'))['value']
d4=json.load(open('dump4.json',encoding='utf-8'))['value']
pads=[]
for p in d4['pads']:
    sh=p['pad'][0]; w=p['pad'][1]/M; h=p['pad'][2]/M; rot=p.get('rot') or 0
    pads.append(dict(id=p['id'],n=str(p['n']),net=p['net'],x=p['x']/M,y=p['y']/M,w=w,h=h,sh=sh,rot=rot,L=p['layer'],hole=p.get('hole')))
lines=[dict(id=l['id'],net=l['net'],L=l['layer'],x1=l['x1']/M,y1=l['y1']/M,x2=l['x2']/M,y2=l['y2']/M,w=l['w']/M) for l in d3['lines']]
vias=[dict(id=v['id'],net=v['net'],x=v['x']/M,y=v['y']/M,d=v['d']/M,hole=v['hole']/M) for v in d3['vias']]

def pad_reach(p, x, y, extra=0.0):
    dx,dy=x-p['x'],y-p['y']
    w,h=p['w'],p['h']
    if p['sh'] in ('ELLIPSE','OVAL'):
        m=max(w,h)/2
        return math.hypot(dx,dy) <= m+extra
    if p['rot'] in (90,270): w,h=h,w
    return abs(dx)<=w/2+extra and abs(dy)<=h/2+extra

def seg_dist_pt(a,b,px,py):
    dx,dy=b[0]-a[0],b[1]-a[1]; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((px-a[0])*dx+(py-a[1])*dy)/L2))
    return math.hypot(px-(a[0]+t*dx),py-(a[1]+t*dy))

# per-net union-find
nets=defaultdict(list)
for p in pads:
    if p['net']: nets[p['net']].append(('P',p['id'],p))
for l in lines:
    if l['net']: nets[l['net']].append(('S',l['id'],l))
for v in vias:
    if v['net']: nets[v['net']].append(('V',v['id'],v))

def analyze(net):
    items=nets[net]
    parent={}
    def find(a):
        while parent.setdefault(a,a)!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    def uni(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    # build touch relations O(n^2)
    segs=[it for it in items if it[0]=='S']; ps=[it for it in items if it[0]=='P']; vs=[it for it in items if it[0]=='V']
    for i in range(len(segs)):
        s=segs[i][2]; k1=('S',s['id'])
        for j in range(i+1,len(segs)):
            t=segs[j][2]
            if s['L']!=t['L']: continue
            # endpoint-seg distance
            d=min(seg_dist_pt((t['x1'],t['y1']),(t['x2'],t['y2']),s['x1'],s['y1']),
                  seg_dist_pt((t['x1'],t['y1']),(t['x2'],t['y2']),s['x2'],s['y2']),
                  seg_dist_pt((s['x1'],s['y1']),(s['x2'],s['y2']),t['x1'],t['y1']),
                  seg_dist_pt((s['x1'],s['y1']),(s['x2'],s['y2']),t['x2'],t['y2']))
            if d<= (s['w']+t['w'])/2+0.012: uni(k1,('S',t['id']))
    for s_it in segs:
        s=s_it[2]
        for p_it in ps:
            p=p_it[2]
            if s['L']==1 and p['L'] not in (1,12): continue
            if s['L']==2 and p['L'] not in (2,12): continue
            if seg_dist_pt((s['x1'],s['y1']),(s['x2'],s['y2']),p['x'],p['y']) <= s['w']/2+max(p['w'],p['h'])/2: uni(('S',s['id']),('P',p['id']))
        for v_it in vs:
            v=v_it[2]
            if seg_dist_pt((s['x1'],s['y1']),(s['x2'],s['y2']),v['x'],v['y']) <= s['w']/2+v['d']/2+0.012: uni(('S',s['id']),('V',v['id']))
    for v_it in vs:
        v=vs[0] if False else v_it[2]
        for p_it in ps:
            p=p_it[2]
            if p['L']!=12: continue
            if math.hypot(v['x']-p['x'],v['y']-p['y'])<=v['d']/2+max(p['w'],p['h'])/2: uni(('V',v['id']),('P',p['id']))
    comps=defaultdict(list)
    for p_it in ps: comps[find(('P',p_it[2]['id']))].append(p_it[2]['n'])
    dangling=[]
    for s_it in segs:
        s=s_it[2]
        for (x,y) in ((s['x1'],s['y1']),(s['x2'],s['y2'])):
            hit=False
            for p_it in ps:
                p=p_it[2]
                if s['L']==1 and p['L'] not in (1,12): continue
                if s['L']==2 and p['L'] not in (2,12): continue
                if seg_dist_pt((x,y),(x,y),p['x'],p['y']) <= s['w']/2+max(p['w'],p['h'])/2+0.02: hit=True; break
            if hit: continue
            for v_it in vs:
                v=v_it[2]
                if math.hypot(x-v['x'],y-v['y'])<=s['w']/2+v['d']/2+0.02: hit=True; break
            if hit: continue
            for t_it in segs:
                t=t_it[2]
                if t is s or t['L']!=s['L']: continue
                if seg_dist_pt((t['x1'],t['y1']),(t['x2'],t['y2']),x,y)<=s['w']/2+t['w']/2+0.02: hit=True; break
            if not hit: dangling.append((s['L'],round(x,2),round(y,2),round(s['w'],2)))
    return comps,dangling

print('=== 1) connectivity by net ===')
bad=0
for net in sorted(nets):
    comps,dang=analyze(net)
    ncomp=len(comps)
    pcount=sum(len(v) for v in comps.values())
    flag=''
    if net=='GND':
        flag='(GND: pour plane, tracks need not join all pads)'
    elif ncomp>1:
        bad+=1; flag='*** OPEN: %d islands %s'%(ncomp,[v for v in comps.values()])
    if dang: flag+=' dangling:%d %s'%(len(dang),dang[:4])
    print(f'{net:12s} pads={pcount:2d} tracks={sum(1 for l in lines if l["net"]==net):3d} vias={sum(1 for v in vias if v["net"]==net):2d} comps={ncomp} {flag}')
print('non-GND open nets:',bad)

print('\n=== 2) widths per net (mm) ===')
for net in sorted(nets):
    ws=[l['w'] for l in lines if l['net']==net]
    if not ws: continue
    from collections import Counter
    cnt=Counter(round(w,2) for w in ws)
    length=sum(math.hypot(l['x2']-l['x1'],l['y2']-l['y1']) for l in lines if l['net']==net)
    print(f'{net:12s} min={min(ws):.2f} max={max(ws):.2f} len={length:6.1f}mm widths={dict(sorted(cnt.items()))}')

print('\n=== 3) IPC-2221 ampacity (1oz, external) ===')
def cap(w,dT=10):
    wmil=w/0.0254; A=wmil*1.378
    return 0.048*(dT**0.44)*(A**0.725)
for w in (0.25,0.5,0.6,0.8,1.0):
    print(f'  {w:.2f}mm: dT10={cap(w,10):.2f}A  dT20={cap(w,20):.2f}A  dT30={cap(w,30):.2f}A')

print('\n=== 4) pads by net sample U2 etc ===')
for net in ('SDA','SCL','AUDIO_L','AUDIO_R','ANT','+3V3'):
    print(net, [(p['n'],p['x'],p['y']) for p in pads if p['net']==net and 70<p['x']<90])
