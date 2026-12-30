import json, math
U=39.3700787
poly=[tuple(p) for p in json.load(open('keepout_poly.json'))]
D=json.load(open('NEWGEO4.json',encoding='utf-8'))['value']
def inside(poly,x,y):
    c=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if ((y1>y)!=(y2>y)) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def dseg(px,py,a,b):
    x1,y1=a; x2,y2=b; dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def dboundary(x,y):
    return min(dseg(x,y,poly[i],poly[(i+1)%len(poly)]) for i in range(len(poly)))
def seg_seg(a,b,c,d):
    # min distance between segments
    def inter(p1,p2,p3,p4):
        def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
        d1=cr(p3,p4,p1); d2=cr(p3,p4,p2); d3=cr(p1,p2,p3); d4=cr(p1,p2,p4)
        return ((d1>0)!=(d2>0)) and ((d3>0)!=(d4>0))
    if inter(a,b,c,d): return 0.0
    return min(dseg(a[0],a[1],c,d),dseg(b[0],b[1],c,d),dseg(c[0],c[1],a,b),dseg(d[0],d[1],a,b))
# self intersection check
n=len(poly); bad=0
for i in range(n):
    for j in range(i+2,n):
        if i==0 and j==n-1: continue
        a,b=poly[i],poly[(i+1)%n]; c,d=poly[j],poly[(j+1)%n]
        def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
        if ((cr(c,d,a)>0)!=(cr(c,d,b)>0)) and ((cr(a,b,c)>0)!=(cr(a,b,d)>0)): bad+=1
print('self-intersections:',bad)
print('area:',round(abs(sum(poly[i][0]*poly[(i+1)%n][1]-poly[(i+1)%n][0]*poly[i][1] for i in range(n))/2),3),'mm2  verts',n)
# 1) trace center line & both edges: clearance to boundary and containment
ants=[l for l in D['lines'] if l['net']=='ANT' and l['L']==1]
mins=[]; out=0
for l in ants:
    a=(l['x1'],l['y1']); b=(l['x2'],l['y2']); w=l['w']; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
    ux,uy=dx/L,dy/L; nx,ny=-uy,ux; N=int(L/0.02)+1
    for i in range(N+1):
        t=i/N; cx,cy=a[0]+t*dx,a[1]+t*dy
        if not inside(poly,cx,cy): out+=1
        for sgn in (-1,0,1):
            ex,ey=cx+nx*w/2*sgn, cy+ny*w/2*sgn
            if not inside(poly,ex,ey): out+=1
            mins.append(dboundary(ex,ey))
print('trace samples: min dist(edge->boundary)=%.3f mm, max=%.3f, outside=%d'%(min(mins),max(mins),out))
# 2) pads fully inside with margin
def pad_pts(p,step=0.03):
    pd=p['pad']; pts=[]
    if pd[0]=='RECT':
        w,h=pd[1]/U,pd[2]/U
        nx=int(w/step)+1; ny=int(h/step)+1
        for i in range(nx+1):
            x=p['x']-w/2+w*i/nx
            for j in (0,ny):
                pts.append((x,p['y']-h/2+h*j/ny))
        for j in range(ny+1):
            y=p['y']-h/2+h*j/ny
            for i in (0,nx):
                pts.append((p['x']-w/2+w*i/nx,y))
    else:
        r=(pd[2]/U if len(pd)>2 else pd[1]/U)/2.0   # pd[2] is outer DIAMETER in mil
        for k in range(360):
            ang=math.radians(k)
            pts.append((p['x']+r*math.cos(ang),p['y']+r*math.sin(ang)))
    return pts
for p in D['pads']:
    if p['net']=='ANT' and p['x']>84 and p['y']>40:
        pts=pad_pts(p)
        ds=[dboundary(x,y) for x,y in pts]; ins=[inside(poly,x,y) for x,y in pts]
        print('  ANT pad',p['n'],'at',p['x'],p['y'],p['pad'],'-> boundary min %.3f mm, all inside=%s'%(min(ds),all(ins)))
# 3) non-ANT top copper vs keepout polygon: min gap & overlaps
print('\nnon-ANT top objects within 6mm of keepout:')
worst=[]
for l in D['lines']:
    if l['net']=='ANT' or l['L']!=1: continue
    a=(l['x1'],l['y1']); b=(l['x2'],l['y2']); hw=l['w']/2
    if not (max(a[0],b[0])>82 and min(a[0],b[0])<98 and max(a[1],b[1])>39 and min(a[1],b[1])<48): continue
    # sample line and compute min distance to boundary & inside test
    N=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/0.02))
    m=9; hit=0
    for i in range(N+1):
        t=i/N; x=a[0]+t*(b[0]-a[0]); y=a[1]+t*(b[1]-a[1])
        if inside(poly,x,y): hit+=1
        m=min(m,dboundary(x,y)-hw)
    if m<3:
        print('  %-8s (%7.3f,%7.3f)->(%7.3f,%7.3f) w%.2f  gap %.3f %s'%(l['net'],a[0],a[1],b[0],b[1],l['w'],m,'*** OVERLAP' if hit else ''))
for p in D['pads']:
    if p['net']=='ANT' or p['L'] not in (1,12): continue
    if not (80<p['x']<99 and 38<p['y']<48): continue
    pts=pad_pts(p); m=min(dboundary(x,y) for x,y in pts); hit=any(inside(poly,x,y) for x,y in pts)
    if m<1.5:
        print('  pad %-8s n%-2s (%7.3f,%7.3f) %-22s gap %.3f %s'%(p['net'],p['n'],p['x'],p['y'],p['pad'],m,'*** OVERLAP' if hit else ''))
