import json, math
from PIL import Image, ImageDraw
U=39.3700787
D=json.load(open('work/geoRF2.json',encoding='utf-8'))['value']
# hw = 0.25(线半宽) + 0.45(净空) = 0.70
A=[(84.059,41.400),(87.083,41.400),(87.083,42.800),(84.059,42.800)]
B=[(87.083,41.400),(89.983,44.300),(89.403,45.700),(87.083,42.800)]
C=[(89.403,45.700),(95.300,45.700),(95.300,44.300),(89.983,44.300)]
POLYS=[('U2',A),('DIAG',B),('J3',C)]
X0,Y0,X1,Y1=83.0,40.0,96.5,47.5; S=200.0
W,H=int((X1-X0)*S),int((Y1-Y0)*S)
img=Image.new('L',(W,H),0); dr=ImageDraw.Draw(img)
def P(x,y): return ((x-X0)*S,(Y1-y)*S)
for _,poly in POLYS: dr.polygon([P(x,y) for x,y in poly],fill=255)
px=img.load()
def get(x,y):
    ix,iy=int((x-X0)*S),int((Y1-y)*S)
    return 0<=ix<W and 0<=iy<H and px[ix,iy]>127
def fully(x,y,r,n=48):
    return all(get(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)) and get(x,y)
print('=== 覆盖验证（线半宽 0.25，即加宽后的 0.5mm 线）')
bad=tot=0
for l in [x for x in D['lines'] if x['net']=='ANT']:
    for i in range(201):
        t=i/200; x=l['x1']+(l['x2']-l['x1'])*t; y=l['y1']+(l['y2']-l['y1'])*t
        tot+=1
        if not fully(x,y,0.25):
            bad+=1
            if bad<=6: print('  缺口 (%.3f,%.3f)'%(x,y))
print('  采样 %d，覆盖不足 %d'%(tot,bad))
print('\n=== 压非 ANT 焊盘')
def padbb(p):
    pd=p.get('pad')
    if not pd or len(pd)<3: return None
    if pd[0]=='RECT': w,h=pd[1]/U,pd[2]/U
    else: w,h=pd[1],pd[2]/U
    return (p['x']-w/2,p['y']-h/2,p['x']+w/2,p['y']+h/2)
c=0
for p in D['pads']:
    if p['net']=='ANT': continue
    bb=padbb(p)
    if not bb: continue
    hit=sum(1 for i in range(25) for j in range(25) if get(bb[0]+(bb[2]-bb[0])*i/24,bb[1]+(bb[3]-bb[1])*j/24))
    if hit: c+=1; print('  压 n%s %s (%.2f,%.2f) %d点'%(p['n'],p['net'],p['x'],p['y'],hit))
print('  合计',c)
print('\n=== 圈入异网走线')
c2=0
for l in D['lines']:
    if l['net']=='ANT': continue
    n=80; k=sum(1 for i in range(n) if get(l['x1']+(l['x2']-l['x1'])*(i+.5)/n,l['y1']+(l['y2']-l['y1'])*(i+.5)/n))
    if k/n>0.1: c2+=1; print('  %s L%d (%.2f,%.2f)->(%.2f,%.2f) %.0f%%'%(l['net'],l['L'],l['x1'],l['y1'],l['x2'],l['y2'],k/n*100))
print('  合计',c2)
print('\n=== 走线加宽后最坏间距')
def seg_pt(x1,y1,x2,y2,px_,py_):
    dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    if L==0: return math.hypot(px_-x1,py_-y1)
    t=max(0,min(1,((px_-x1)*dx+(py_-y1)*dy)/L))
    return math.hypot(px_-(x1+t*dx),py_-(y1+t*dy))
worst=[]
for l in [x for x in D['lines'] if x['net']=='ANT']:
    for o in D['lines']:
        if o['net']=='ANT': continue
        d=min(seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],o['x1'],o['y1']),
              seg_pt(l['x1'],l['y1'],l['x2'],l['y2'],o['x2'],o['y2']),
              seg_pt(o['x1'],o['y1'],o['x2'],o['y2'],l['x1'],l['y1']),
              seg_pt(o['x1'],o['y1'],o['x2'],o['y2'],l['x2'],l['y2']))
        worst.append((d-0.25-o['w']/2,o['net'],o['L'],o['x1'],o['y1'],o['x2'],o['y2']))
worst.sort()
print('  ANT(0.5) 到异网走线的最小边缘净距：')
for w in worst[:4]: print('    %.3f mm  vs %-6s L%d (%.2f,%.2f)->(%.2f,%.2f)'%(w[0],w[1],w[2],w[3],w[4],w[5],w[6]))
