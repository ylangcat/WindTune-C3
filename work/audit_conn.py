import json,math
from collections import defaultdict
D=json.load(open('FINAL11.json',encoding='utf-8'))['value']
U=39.3700787
pads=D['pads']; lines=D['lines']; vias=D['vias']
def padshape(p):
    pd=p['pad']; sh=pd[0]
    if sh=='RECT':
        w,h=pd[1]/U,pd[2]/U
    elif sh=='OVAL':
        # oval: [shape, w?, h?] check; use pd[2]/U likely length, pd[1]/U? print sample
        w=max(pd[1]/U,pd[2]/U); h=min(pd[1]/U,pd[2]/U)
    else:
        w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
    # pad rotation: handles 90/270 by swapping? we will ignore rotations for now unless rotated pads exist
    return sh,w,h,(p.get('rot') or 0)
def d_pt_rect(px,py,p):
    sh,w,h,rot=padshape(p)
    dx,dy=px-p['x'],py-p['y']
    if rot in (90,270): w,h=h,w
    if sh in ('RECT','OVAL'):
        qx=max(abs(dx)-w/2,0); qy=max(abs(dy)-h/2,0)
        return math.hypot(qx,qy)
    else:
        r=w/2
        return max(0,math.hypot(dx,dy)-r)
def seg_pt(x1,y1,x2,y2,px,py):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy)),t
def seg_seg(a,b,c,d):
    # approx: min of endpoint distances + intersection
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    d1=cr(c,d,a); d2=cr(c,d,b); d3=cr(a,b,c); d4=cr(a,b,d)
    if ((d1>0)!=(d2>0)) and ((d3>0)!=(d4>0)): return 0.0
    return min(seg_pt(a[0],a[1],b[0],b[1],c[0],c[1])[0],seg_pt(a[0],a[1],b[0],b[1],d[0],d[1])[0],
               seg_pt(c[0],c[1],d[0],d[1],a[0],a[1])[0],seg_pt(c[0],c[1],d[0],d[1],b[0],b[1])[0])
def layer_ok(L,a,b):
    s={1,2}
    if L==1: sa={1,12}
    elif L==2: sa={2,12}
    else: sa={1,2}
    return (a in sa) and (b in sa)
class UF:
    def __init__(s,n): s.p=list(range(n))
    def f(s,x):
        while s.p[x]!=x: s.p[x]=s.p[s.p[x]]; x=s.p[x]
        return x
    def u(s,a,b):
        a,b=s.f(a),s.f(b)
        if a!=b: s.p[a]=b
by=defaultdict(list)
for i,p in enumerate(pads): by[p['net']].append(('pad',i))
for i,l in enumerate(lines): by[l['net']].append(('line',i))
for i,v in enumerate(vias): by[v['net']].append(('via',i))
TOL=0.012
report={}
for net,items in sorted(by.items()):
    if not net: continue
    n=len(items); uf=UF(n)
    def geom(kind,i):
        if kind=='pad':
            p=pads[i]; return p
        if kind=='line': return lines[i]
        return vias[i]
    for a in range(n):
        ka,ia=items[a]
        for b in range(a+1,n):
            kb,ib=items[b]
            if ka=='pad' and kb=='pad':
                # ignore pad-pad (components' own pins not same net normally)
                continue
            ga,gb=geom(ka,ia),geom(kb,ib)
            conn=False
            if ka=='line' and kb=='line':
                la,lb=ga,gb
                if la['L']!=lb['L']: continue
                d=seg_seg((la['x1'],la['y1']),(la['x2'],la['y2']),(lb['x1'],lb['y1']),(lb['x2'],lb['y2']))
                conn = d <= (la['w']+lb['w'])/2 + TOL
            elif ka=='via' and kb=='via':
                conn = math.hypot(ga['x']-gb['x'],ga['y']-gb['y']) <= (ga['d']+gb['d'])/2+TOL
            elif ka=='via' and kb=='line' or ka=='line' and kb=='via':
                v=ga if ka=='via' else gb; l=gb if ka=='via' else ga
                d,t=seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],v['x'],v['y'])
                conn = d <= v['d']/2 + l['w']/2 + TOL
            elif ka=='pad' and kb=='line' or ka=='line' and kb=='pad':
                p=ga if ka=='pad' else gb; l=gb if ka=='pad' else ga
                if not layer_ok(l['L'],p['L'],p['L']): continue
                d,t=seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],p['x'],p['y'])
                conn = d <= l['w']/2 + 0.01  # line centerline touches pad shape (approx)
                if not conn:
                    # line crosses/ends on pad: check line endpoint inside pad or pad center near seg
                    dd=d_pt_rect(p['x'],p['y'],{'x':p['x'],'y':p['y'],'pad':p['pad'],'rot':p.get('rot',0)})
                    # check both line endpoints dist to pad shape
                    for (ex,ey) in ((l['x1'],l['y1']),(l['x2'],l['y2'])):
                        if d_pt_rect(ex,ey,p) <= l['w']/2+0.01: conn=True
                    # or pad center within line width/2 + pad inradius
                    sh,w,h,rot=padshape(p)
                    if seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],p['x'],p['y'])[0] <= l['w']/2 + min(w,h)/2:
                        conn=True
            elif ka=='pad' and kb=='via' or ka=='via' and kb=='pad':
                p=ga if ka=='pad' else gb; v=gb if ka=='pad' else ga
                if v['d']/2 >= d_pt_rect(v['x'],v['y'],p)-TOL: conn=True
            if conn: uf.u(a,b)
    roots=defaultdict(list)
    for i in range(n): roots[uf.f(i)].append(items[i])
    report[net]={r:len(v) for r,v in roots.items()}
    if net!='GND' and len(roots)>1:
        print('!! %s split into %d groups:'%(net,len(roots)))
        for r,g in roots.items():
            print('   grp size',len(g),[ (k, (pads[i]['n'],round(pads[i]['x'],2),round(pads[i]['y'],2)) if k=='pad' else (round(geom(k,i)['x1'],2),round(geom(k,i)['y1'],2)) if k=='line' else (round(geom(k,i)['x'],2),round(geom(k,i)['y'],2))) for k,i in g])
print('\nnon-GND nets all single group?', all(len(v)==1 for n,v in report.items() if n!='GND' and n))
print('\nGND groups detailed:')
g=report['GND']
for r,items in g.items():
    pass
# recompute GND groups listing pads in each group
items=by['GND']; n=len(items); uf=UF(n)
pv=0.0
for a in range(n):
    ka,ia=items[a]
    for b in range(a+1,n):
        kb,ib=items[b]
        if ka=='pad' and kb=='pad': continue
        ga,gb=geom(ka,ia),geom(kb,ib); conn=False
        if ka=='line' and kb=='line':
            if ga['L']==gb['L']:
                conn=seg_seg((ga['x1'],ga['y1']),(ga['x2'],ga['y2']),(gb['x1'],gb['y1']),(gb['x2'],gb['y2']))<= (ga['w']+gb['w'])/2+TOL
        elif ka=='via' and kb=='via': conn=math.hypot(ga['x']-gb['x'],ga['y']-gb['y'])<=(ga['d']+gb['d'])/2+TOL
        elif ka=='via' and kb=='line' or ka=='line' and kb=='via':
            v=ga if ka=='via' else gb; l=gb if ka=='via' else ga
            conn=seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],v['x'],v['y'])[0]<=v['d']/2+l['w']/2+TOL
        elif ka=='pad' and kb=='line' or ka=='line' and kb=='pad':
            p=ga if ka=='pad' else gb; l=gb if ka=='pad' else ga
            if layer_ok(l['L'],p['L'],p['L']):
                conn=seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],p['x'],p['y'])[0]<=l['w']/2+0.01
                if not conn:
                    for (ex,ey) in ((l['x1'],l['y1']),(l['x2'],l['y2'])):
                        if d_pt_rect(ex,ey,p)<=l['w']/2+0.01: conn=True
                    sh,w,h,rot=padshape(p)
                    if seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],p['x'],p['y'])[0]<=l['w']/2+min(w,h)/2: conn=True
        elif ka=='pad' and kb=='via' or ka=='via' and kb=='pad':
            p=ga if ka=='pad' else gb; v=gb if ka=='pad' else ga
            conn=v['d']/2>=d_pt_rect(v['x'],v['y'],p)-TOL
        if conn: uf.u(a,b)
roots=defaultdict(list)
for i in range(n): roots[uf.f(i)].append(items[i])
print('GND item groups (before pour):',len(roots))
for r,gp in sorted(roots.items(),key=lambda kv:-len(kv[1])):
    padsn=[pads[i]['n'] for k,i in gp if k=='pad']; vi=[ (round(vias[i]['x'],1),round(vias[i]['y'],1)) for k,i in gp if k=='via']
    print('  size',len(gp),'pads',padsn[:12],'vias',vi[:6])
