import json, math
from PIL import Image, ImageDraw, ImageFont
D = json.load(open('work/dump.json', encoding='utf-8'))['value']
U = 39.3700787
f13 = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
f15 = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 15)
f18 = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 18)
f14z = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 14)

# ---------- 右：板区 ----------
X1,Y1,X2,Y2 = 71.0, 3.0, 96.5, 33.0
S = 27.0
W,H = int((X2-X1)*S), int((Y2-Y1)*S)
board = Image.new('RGB',(W,H),(16,24,18))
dr = ImageDraw.Draw(board,'RGBA')
def P(x,y): return ((x-X1)*S,(Y2-y)*S)
for gx in range(int(X1),int(X2)+1):
    dr.line([P(gx,Y1),P(gx,Y2)],fill=(255,255,255,12))
for gy in range(int(Y1),int(Y2)+1):
    dr.line([P(X1,gy),P(X2,gy)],fill=(255,255,255,12))

CUR=[(75.451,6.096,'C22.1'),(76.949,6.096,'C22.2'),(80.861,6.096,'C8.1'),(81.699,6.096,'C8.2'),
     (74.882,10.279,'MONO'),(77.381,10.279,'GND'),(79.880,10.279,'MONO'),(89.380,10.279,'+5V'),(91.879,10.279,'GND'),
     (74.381,25.281,'SPK_L-'),(77.381,25.281,'SPK_L+'),(88.880,25.281,'SPK_R+'),(91.879,25.281,'SPK_R-')]
NEW=[(75.005,8.385,'MONO'),(77.605,8.385,'GND'),(80.275,8.385,'MONO'),(88.535,8.385,'+5V'),(91.255,8.385,'GND'),
     (75.320,27.175,'SPK_L-'),(77.940,27.175,'SPK_L+'),(88.331,27.175,'SPK_R+'),(90.940,27.175,'SPK_R-')]

# 模块真实外框 18 x 21
mx1,my1,mx2,my2 = 74.13,7.275,92.13,28.275
dr.rectangle([P(mx1,my2),P(mx2,my1)], outline=(255,255,255,120), width=1)
dr.text((P(mx1,my2)[0]+4,P(mx1,my2)[1]+2),'模块 18 x 21',font=f14z,fill=(230,230,230,200))

COL={'GND':(150,40,40),'+5V':(210,110,40),'ANT':(250,225,70),'AUDIO_L':(80,180,80),
     'AUDIO_R':(80,160,200),'PAM_L':(140,220,140),'PAM_R':(120,200,230),'MONO':(180,120,220)}
for l in D['lines']:
    if l.get('net') not in COL and l.get('net','').startswith('SPK'): pass
    c=COL.get(l.get('net'),(120,120,130))
    a=235 if l['L']==1 else 120
    dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=c+(a,),width=max(1,int(l['w']*S)))

for x,y,nm in CUR:
    px,py=P(x,y); r=0.85*S
    dr.ellipse([px-r,py-r,px+r,py+r],fill=(200,175,120,235))
for x,y,nm in NEW:
    px,py=P(x,y); r=0.85*S
    dr.ellipse([px-r,py-r,px+r,py+r],outline=(80,230,255,255),width=2)
    dr.line([px-r-5,py,px+r+5,py],fill=(80,230,255,120))
    dr.line([px,py-r-5,px,py+r+5],fill=(80,230,255,120))
# 尺寸标注
ax=P(83.13,8.385); bx=P(83.13,27.175)
dr.line([ax[0]+46,ax[1],ax[0]+46,bx[1]],fill=(255,90,90,220),width=1)
dr.text((ax[0]+50,(ax[1]+bx[1])/2-8),'18.79',font=f13,fill=(255,120,120,255))
dr.text((ax[0]+50,(ax[1]+bx[1])/2+6),'(现 15.00)',font=f13,fill=(255,160,160,200))

board.save('work/cmp_board.png')

# ---------- 左：实物校正图 ----------
mod = Image.open('work/mod_rect2.png').convert('RGB')
dm = ImageDraw.Draw(mod,'RGBA')
MS=60.0
MEAS=[(1.19,0.86),(1.17,3.45),(1.18,13.73),(1.19,16.31),(19.98,1.20),(19.95,3.89),(19.88,12.06),(19.89,14.70),(19.87,17.27)]
for x,y in MEAS:
    px,py=x*MS,y*MS
    dm.ellipse([px-46,py-46,px+46,py+46],outline=(255,40,200,255),width=3)
dm.text((6,6),'rectified 21 x 18 mm  (px/marked = pad centres)',font=f13,fill=(255,255,120,255))
mod.save('work/cmp_mod.png')

# ---------- 合成 ----------
TW = board.width + mod.width//2 + 24
TH = max(board.height, mod.height//2)
out = Image.new('RGB',(TW,TH+34),(10,12,14))
d2 = ImageDraw.Draw(out,'RGBA')
m2 = mod.resize((mod.width//2, mod.height//2), Image.LANCZOS)
out.paste(m2,(0,34))
out.paste(board,(m2.width+24,34))
d2.text((6,6),'左：实物透视校正（粉圈=焊盘中心）',font=f18,fill=(240,240,240,255))
d2.text((m2.width+30,6),'右：现在板上的焊盘（黄）vs 实物量出的位置（青）',font=f18,fill=(240,240,240,255))
out.save('work/cmp.png')
print('ok', out.size)
