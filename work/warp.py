from PIL import Image, ImageDraw, ImageFont

p=r'art_input.jpg'  # 输入插画原图（本地路径已脱敏）
im=Image.open(p).convert('RGB')

# 板四角 -> 分子(21 x 18 mm)
# A 左上(209,154)->(0,0)  B 右上(709,255)->(21,0)  C 右下(597,614)->(21,18)  D 左下(84,523)->(0,18)
SRC=[(209,154),(709,255),(597,614),(84,523)]
S=60.0
OUT=(int(21*S), int(18*S))
DST=[(0,0),(21*S,0),(21*S,18*S),(0,18*S)]

# 解单应： dst -> src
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
print('coeff',[round(v,6) for v in k])
w=im.transform(OUT, Image.PERSPECTIVE, k, Image.BICUBIC)
w.save('work/mod_rect.png')

# 叠 1mm / 5mm 网格
d=ImageDraw.Draw(w,'RGBA')
f9=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',14)
for mm in range(0,22):
    x=mm*S
    d.line([(x,0),(x,OUT[1])], fill=(255,0,255,60 if mm%5 else 110))
    if mm%5==0: d.text((x+2,2),str(mm),font=f9,fill=(255,255,0,255))
for mm in range(0,19):
    y=mm*S
    d.line([(0,y),(OUT[0],y)], fill=(255,0,255,60 if mm%5 else 110))
    if mm%5==0: d.text((2,y+1),str(mm),font=f9,fill=(255,255,0,255))
w.save('work/mod_grid.png')
print(w.size)
