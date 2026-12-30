import math, json
from PIL import Image, ImageDraw

# ---- 几何定义（mm）----
TRACE=[(85.509,42.1005),(86.793,42.100),(89.694,45.000),(94.000,45.001)]  # ANT 中心线
HW=0.25     # 线半宽
CLR=0.45    # 净空目标
R=HW+CLR    # 0.70
# pad10 (U2) RECT 2.0x1.2 centered (85.509,42.1005)
PAD10=(85.509,42.1005,2.0,1.2)
# J3 pad5 circle dia 2.5 centered (94.000,45.001)
J3=(94.000,45.001,1.25)

X0,Y0,X1,Y1=83.0,40.0,97.0,47.2
S=250.0  # px per mm -> 0.004 mm/px
W=int(round((X1-X0)*S)); H=int(round((Y1-Y0)*S))
img=Image.new('L',(W,H),0); d=ImageDraw.Draw(img)
def P(x,y): return ((x-X0)*S,(y-Y0)*S)   # y grows down in image; mm y up -> use (y-Y0) then flip at export
# capsule chain: thick line with round caps/joints (draw circles at vertices)
wpx=int(round(2*R*S))
for i in range(len(TRACE)-1):
    a=P(*TRACE[i]); b=P(*TRACE[i+1])
    d.line([a,b],fill=255,width=wpx)
for (x,y) in TRACE:
    px,py=P(x,y); rr=R*S
    d.ellipse([px-rr,py-rr,px+rr,py+rr],fill=255)
# pad10 buffer 0.45 -> rounded rect radius 0.45
cx,cy,pw,ph=PAD10
bx0=(cx-pw/2-CLR-X0)*S; by0=(cy-ph/2-CLR-Y0)*S; bx1=(cx+pw/2+CLR-X0)*S; by1=(cy+ph/2+CLR-Y0)*S
d.rounded_rectangle([bx0,by0,bx1,by1],radius=CLR*S,fill=255)
# J3 center pad buffer
jx,jy,jr=J3
px,py=P(jx,jy); rr=(jr+CLR)*S
d.ellipse([px-rr,py-rr,px+rr,py+rr],fill=255)

pix=img.load()
def fg(x,y): return 0<=x<W and 0<=y<H and pix[x,y]>127

# ---- 提取边界有向边（像素角点，y 向下）----
edges={}
def add(a,b): edges.setdefault(a,[]).append(b)
bnd=[]
for y in range(H):
    row_y0=y
    for x in range(W):
        if pix[x,y]<=127: continue
        if not fg(x,y-1): add((x,y),(x+1,y))
        if not fg(x+1,y): add((x+1,y),(x+1,y+1))
        if not fg(x,y+1): add((x+1,y+1),(x,y+1))
        if not fg(x-1,y): add((x,y+1),(x,y))
print('vertices with edges',len(edges))
# chain
start=min(edges.keys(), key=lambda p:(p[1],p[0]))
loop=[start]; prev_dir=None; cur=start
visited=set()
while True:
    outs=[v for v in edges.get(cur,[]) if (cur,v) not in visited]
    if not outs: break
    if len(outs)==1: nxt=outs[0]
    else:
        # pick by turn rule (prefer right turn) using incoming direction
        if prev_dir is None: nxt=outs[0]
        else:
            dx,dy=prev_dir
            def score(v):
                ex,ey=v[0]-cur[0],v[1]-cur[1]
                cross=dx*ey-dy*ex; dot=dx*ex+dy*ey
                return cross*2+dot
            nxt=max(outs,key=lambda v: -score(v))  # rightmost turn
    visited.add((cur,nxt)); loop.append(nxt); prev_dir=(nxt[0]-cur[0],nxt[1]-cur[1]); cur=nxt
    if cur==start: break
print('loop pts',len(loop),'closed',loop[-1]==loop[0],'remaining edges',sum(len(v) for k,v in edges.items())-len(visited))
pts=loop[:-1]
# pixel corners -> mm (x: X0+px/S ; y: Y1 - py/S ... choose consistent: y_mm = Y0 + py/S? no: we drew with (y-Y0)*S so mm y = Y0 + py/S)
pts_mm=[(X0+x/S, Y0+y/S) for (x,y) in pts]

# Douglas-Peucker (closed polyline approx)
def dp(points, eps):
    if len(points)<3: return points
    # find farthest from chord
    a=points[0]; b=points[-1]
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy)
    md=-1; mi=0
    for i in range(1,len(points)-1):
        px,py=points[i]
        if L<1e-12: dist=math.hypot(px-ax,py-ay)
        else: dist=abs(dy*(px-ax)-dx*(py-ay))/L
        if dist>md: md=dist; mi=i
    if md>eps:
        left=dp(points[:mi+1],eps); right=dp(points[mi:],eps)
        return left[:-1]+right
    return [a,b]
# split loop at the two farthest points to run closed DP
def simplify_closed(pts,eps):
    # find point farthest from pts[0]
    far=max(range(len(pts)),key=lambda i:(pts[i][0]-pts[0][0])**2+(pts[i][1]-pts[0][1])**2)
    p1=pts[:far+1]; p2=pts[far:]+[pts[0]]
    s1=dp(p1,eps); s2=dp(p2,eps)
    return s1[:-1]+s2[:-1]
simp=simplify_closed(pts_mm,0.006)
print('simplified pts',len(simp))
# remove near-duplicate
clean=[]
for p in simp:
    if not clean or math.hypot(p[0]-clean[-1][0],p[1]-clean[-1][1])>0.02: clean.append(p)
if math.hypot(clean[0][0]-clean[-1][0],clean[0][1]-clean[-1][1])<0.02: clean.pop()
print('clean pts',len(clean))
# polygon area & winding
def area(poly):
    s=0
    for i in range(len(poly)):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%len(poly)]
        s+=x1*y2-x2*y1
    return s/2
print('area mm2',round(abs(area(clean)),3),'winding', 'ccw' if area(clean)>0 else 'cw')
json.dump([(round(x,3),round(y,3)) for x,y in clean],open('keepout_poly.json','w'))
print(clean[:8])
