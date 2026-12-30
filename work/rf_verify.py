import json, math
from PIL import Image, ImageDraw
U=39.3700787
D=json.load(open('work/geoRF.json',encoding='utf-8'))['value']
A=[(84.059,41.525),(87.032,41.525),(87.032,43.150),(84.059,43.150)]
B=[(87.032,41.525),(89.932,44.425),(89.454,45.575),(87.032,43.150)]
C=[(89.454,45.575),(95.300,45.575),(95.300,44.425),(89.932,44.425)]
POLYS=[A,B,C]
X0,Y0,X1,Y1=83.0,40.0,96.5,47.0
S=200.0
W,H=int((X1-X0)*S),int((Y1-Y0)*S)
img=Image.new('L',(W,H),0); dr=ImageDraw.Draw(img)
def P(x,y): return ((x-X0)*S,(Y1-y)*S)
for poly in POLYS:
    dr.polygon([P(x,y) for x,y in poly],fill=255)
px=img.load()
def get(x,y):
    ix,iy=int((x-X0)*S),int((Y1-y)*S)
    if 0<=ix<W and 0<=iy<H: return px[ix,iy]>127
    return False
def fully(x,y,r,n=36):
    for i in range(n):
        a=2*math.pi*i/n
        if not get(x+r*math.cos(a),y+r*math.sin(a)): return False
    return get(x,y)
print('=== 光栅化并集验证 (S=200px/mm)')
print('   并集面积 = %.3f mm2'%(sum(1 for xx in range(W) for yy in range(H) if px[xx,yy]>127)/(S*S)))
bad=0; tot=0; minm=9
for l in [x for x in D['lines'] if x['net']=='ANT']:
    n=200
    for i in range(n+1):
        t=i/n; x=l['x1']+(l['x2']-l['x1'])*t; y=l['y1']+(l['y2']-l['y1'])*t
        tot+=1
        if not fully(x,y,0.125):
            bad+=1
            if bad<=6: print('   缺口 @(%.3f,%.3f)'%(x,y))
print('   采样 %d 点，覆盖不足 %d 点'%(tot,bad))
# 净空验证：沿走线找最内点距并集边界
def dist_to_edge(x,y,rmax=1.5,step=0.005):
    # 向内推进直到出界
    best=None
    for i in range(64):
        a=2*math.pi*i/64; r=0.0
        while r<rmax and get(x+r*math.cos(a),y+r*math.sin(a)): r+=step
        if best is None or r<best: best=r
    return best
mins=[]
for l in [x for x in D['lines'] if x['net']=='ANT']:
    n=40
    for i in range(n+1):
        t=i/n; x=l['x1']+(l['x2']-l['x1'])*t; y=l['y1']+(l['y2']-l['y1'])*t
        mins.append(dist_to_edge(x,y))
mins.sort()
print('   单侧净空(从线中心算) 最小 %.3f / 中位 %.3f mm  → 从线边缘算净空 %.3f..%.3f'%(mins[0],mins[len(mins)//2],mins[0]-0.125,mins[len(mins)//2]-0.125))
# 压焊盘
def padbb(p):
    pd=p.get('pad')
    if not pd or len(pd)<3: return None
    if pd[0]=='RECT': w,h=pd[1]/U,pd[2]/U
    else: w,h=pd[1],pd[2]/U
    return (p['x']-w/2,p['y']-h/2,p['x']+w/2,p['y']+h/2)
print('\n=== 压非 ANT 焊盘')
c=0
for p in D['pads']:
    if p['net']=='ANT': continue
    bb=padbb(p)
    if not bb: continue
    hit=0
    for i in range(25):
        for j in range(25):
            x=bb[0]+(bb[2]-bb[0])*i/24; y=bb[1]+(bb[3]-bb[1])*j/24
            if get(x,y): hit+=1
    if hit>0: c+=1; print('   压 n%s %s (%.3f,%.3f) 命中 %d 点'%(p['n'],p['net'],p['x'],p['y'],hit))
print('   合计',c)
