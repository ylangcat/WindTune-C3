import json, math
U=39.3700787
D=json.load(open('work/geoRF.json',encoding='utf-8'))['value']

# ---- 新的三块禁布区（mm，y 向上）----
A=[(84.059,41.525),(87.032,41.525),(87.032,43.150),(84.059,43.150)]
B=[(87.032,41.525),(89.932,44.425),(89.454,45.575),(87.032,43.150)]
C=[(89.454,45.575),(95.300,45.575),(95.300,44.425),(89.932,44.425)]
POLYS=[('RF_L1_FEED_U2',A),('RF_L1_FEED_DIAG',B),('RF_L1_FEED_J3',C)]

def inside(poly,x,y):
    c=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def dseg(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    if L==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def d_poly(poly,x,y):
    d=min(dseg(x,y,poly[i][0],poly[i][1],poly[(i+1)%len(poly)][0],poly[(i+1)%len(poly)][1]) for i in range(len(poly)))
    return d if not inside(poly,x,y) else -d

print('=== 1) ANT 走线覆盖：每点到最近禁布区边界的距离（负=在内）')
ANT=[l for l in D['lines'] if l['net']=='ANT']
worst=[]
for l in ANT:
    L=math.hypot(l['x2']-l['x1'],l['y2']-l['y1'])
    for i in range(101):
        t=i/100; x=l['x1']+(l['x2']-l['x1'])*t; y=l['y1']+(l['y2']-l['y1'])*t
        d=min(d_poly(p,x,y) for _,p in POLYS)
        worst.append((d,x,y,l['x1'],l['y1'],l['x2'],l['y2']))
worst.sort()
print('  最小边距(最内) = %.3f mm   最大 = %.3f mm'%(worst[0][0],worst[-1][0]))
print('  线半宽 0.125 → 最小净空 = %.3f mm'%(abs(worst[0][0])-0.125))
bad=[w for w in worst if w[0]>-0.125]
print('  未被完全覆盖的采样点:',len(bad),'/',len(worst))
for w in bad[:5]: print('    (%.2f,%.2f) d=%.3f'%(w[1],w[2],w[0]))

print('\n=== 2) 是否压到非 ANT 焊盘')
def pad_bbox(p):
    pd=p.get('pad')
    if not pd or len(pd)<3: return None
    if pd[0]=='RECT': w,h=pd[1]/U,pd[2]/U
    else: w,h=pd[1],pd[2]/U
    return (p['x']-w/2,p['y']-h/2,p['x']+w/2,p['y']+h/2)
def bbox_hit_poly(bb,poly):
    x1,y1,x2,y2=bb; n=24
    for i in range(n+1):
        for j in range(n+1):
            x=x1+(x2-x1)*i/n; y=y1+(y2-y1)*j/n
            if inside(poly,x,y): return True
    for i in range(len(poly)):
        px,py=poly[i]
        if x1<=px<=x2 and y1<=py<=y2: return True
    return False
hit=0
for name,poly in POLYS:
    for p in D['pads']:
        if p['net']=='ANT': continue
        bb=pad_bbox(p)
        if not bb: continue
        if bbox_hit_poly(bb,poly):
            hit+=1; print('  %s 压 pad n%-2s %-8s (%.3f,%.3f)'%(name,p['n'],p['net'],p['x'],p['y']))
print('  合计',hit,'处')

print('\n=== 3) 是否圈进异网走线（>10% 在内）')
cnt=0
for name,poly in POLYS:
    for l in D['lines']:
        if l['net']=='ANT': continue
        n=80; c=0
        for i in range(n):
            t=(i+0.5)/n; x=l['x1']+(l['x2']-l['x1'])*t; y=l['y1']+(l['y2']-l['y1'])*t
            if inside(poly,x,y): c+=1
        if c/n>0.10:
            cnt+=1; print('  %s 内 %-6s L%d w%.2f (%.2f,%.2f)->(%.2f,%.2f) %.0f%%'%(name,l['net'],l['L'],l['w'],l['x1'],l['y1'],l['x2'],l['y2'],c/n*100))
print('  合计',cnt)

print('\n=== 4) 三块之间是否重叠（面积）')
def clip_area(P,Q):
    # Sutherland-Hodgman: P clip by Q
    def cl(poly,a,b):
        out=[]; n=len(poly)
        def side(p): return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        for i in range(n):
            cur=poly[i]; nxt=poly[(i+1)%n]
            sc,sn=side(cur),side(nxt)
            if sc>=0: out.append(cur)
            if (sc>0)!=(sn>0):
                t=sc/(sc-sn); out.append((cur[0]+(nxt[0]-cur[0])*t, cur[1]+(nxt[1]-cur[1])*t))
        return out
    out=P[:]
    for i in range(len(Q)):
        if not out: break
        out=cl(out,Q[i],Q[(i+1)%len(Q)])
    if len(out)<3: return 0.0
    a=0
    for i in range(len(out)):
        x1,y1=out[i]; x2,y2=out[(i+1)%len(out)]
        a+=x1*y2-x2*y1
    return abs(a)/2
for i in range(len(POLYS)):
    for j in range(i+1,len(POLYS)):
        a=clip_area(POLYS[i][1],POLYS[j][1])
        print('  %s ∩ %s = %.4f mm2'%(POLYS[i][0],POLYS[j][0],a))
