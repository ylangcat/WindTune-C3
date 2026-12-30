from PIL import Image, ImageDraw, ImageFont
from collections import deque
p=r'art_input.jpg'  # 输入插画原图（本地路径已脱敏）
im=Image.open(p).convert('RGB')
SRC=[(205.6,161.4),(708.7,253.4),(598.0,606.7),(83.2,524.3)]
S=60.0; OUT=(int(21*S), int(18*S))
DST=[(0,0),(21*S,0),(21*S,18*S),(0,18*S)]
def solve():
    A=[];b=[]
    for (u,v),(x,y) in zip(DST,SRC):
        A.append([u,v,1,0,0,0,-u*x,-v*x]); b.append(x)
        A.append([0,0,0,u,v,1,-u*y,-v*y]); b.append(y)
    n=8
    for i in range(n):
        piv=max(range(i,n), key=lambda r: abs(A[r][i]))
        A[i],A[piv]=A[piv],A[i]; b[i],b[piv]=b[piv],b[i]
        for r in range(n):
            if r==i: continue
            f=A[r][i]/A[i][i]
            if f:
                for c in range(i,n): A[r][c]-=f*A[i][c]
                b[r]-=f*b[i]
    return [b[i]/A[i][i] for i in range(n)]
k=solve()
w=im.transform(OUT, Image.PERSPECTIVE, k, Image.BICUBIC)
w.save('work/mod_rect2.png')
px=w.load(); W,H=w.size
step=2; mw,mh=W//step,H//step
mask=[[False]*mw for _ in range(mh)]
for j in range(mh):
    for i in range(mw):
        r,g,b=px[i*step,j*step]
        if min(r,g,b)>145 and max(r,g,b)-min(r,g,b)<50: mask[j][i]=True
seen=[[False]*mw for _ in range(mh)]
pads=[]
for j in range(mh):
    for i in range(mw):
        if mask[j][i] and not seen[j][i]:
            q=deque([(i,j)]); seen[j][i]=True; cells=[]
            while q:
                x,y=q.popleft(); cells.append((x,y))
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
                    nx,ny=x+dx,y+dy
                    if 0<=nx<mw and 0<=ny<mh and mask[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx]=True; q.append((nx,ny))
            n=len(cells); xs=[c[0] for c in cells]; ys=[c[1] for c in cells]
            ww=(max(xs)-min(xs))*step/S; hh=(max(ys)-min(ys))*step/S
            if n>800 and 1.2<ww<2.6 and 1.2<hh<2.6:
                pads.append((sum(xs)/n*step/S, sum(ys)/n*step/S, ww, hh))
# 只保留靠左右边（x<3 或 x>18）的
edge=[p for p in pads if p[0]<3 or p[0]>18]
L=sorted([p for p in edge if p[0]<3], key=lambda p:p[1])
R=sorted([p for p in edge if p[0]>18], key=lambda p:p[1])
print('左边列:')
for p in L: print('   x=%.2f y=%.2f  %.2fx%.2f'%p)
print('右边列:')
for p in R: print('   x=%.2f y=%.2f  %.2fx%.2f'%p)
def diffs(a): return [round(a[i+1]-a[i],2) for i in range(len(a)-1)]
print('左列间距', diffs([p[1] for p in L]), ' 跨距%.2f'%(L[-1][1]-L[0][1]))
print('右列间距', diffs([p[1] for p in R]), ' 跨距%.2f'%(R[-1][1]-R[0][1]))
