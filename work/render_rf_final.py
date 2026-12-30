import json, math
from PIL import Image, ImageDraw, ImageFont
U=39.3700787
D=json.load(open('work/geoRF3.json',encoding='utf-8'))['value']
POLYS=[]
for r in D['regs']:
    p=r['poly']
    if p[2]=='L':
        pts=[(p[0],p[1])]+[(p[i],p[i+1]) for i in range(3,len(p),2)][:-1]
        POLYS.append([(x/U,y/U) for x,y in pts])
X0,X1,Y0,Y1=82.6,96.8,39.4,47.8
S=54.0; W,H=int((X1-X0)*S),int((Y1-Y0)*S)
f=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",14)
fs=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",11)
def P(x,y): return ((x-X0)*S,(Y1-y)*S)
def padbb(p):
    pd=p.get('pad')
    if not pd or len(pd)<3: return None
    if pd[0]=='RECT': w,h=pd[1]/U,pd[2]/U
    else: w,h=pd[1],pd[2]/U
    return (p['x']-w/2,p['y']-h/2,p['x']+w/2,p['y']+h/2)
def scene(layer_mode):
    im=Image.new('RGB',(W,H),(14,18,22)); dr=ImageDraw.Draw(im,'RGBA')
    for gx in range(83,97): dr.line([P(gx,Y0),P(gx,Y1)],fill=(255,255,255,18))
    for gy in range(40,48): dr.line([P(X0,gy),P(X1,gy)],fill=(255,255,255,18))
    if layer_mode=='L2':
        # 底层 GND 铺铜：整片（模拟）
        dr.rectangle([0,0,W,H],fill=(80,150,255,26))
        for l in D['lines']:
            if l['L']==2:
                dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=(90,170,255,190),width=max(2,int(l['w']*S)))
        for v in D['vias']:
            a=P(v['x'],v['y']); r=max(3,(v.get('dia') or 0.8)/2*S)
            dr.ellipse([a[0]-r,a[1]-r,a[0]+r,a[1]+r],fill=(120,190,255,150),outline=(160,210,255,240))
        dr.text(P(X0+0.15,Y1-0.6),'L2 底层：完整 GND 平面（射频回流参考）',font=f,fill=(140,200,255,255))
        dr.text(P(X0+0.15,Y1-1.25),'无任何异网走线穿过 → 不要挖空',font=fs,fill=(150,190,255,230))
    else:
        for poly in POLYS:
            dr.polygon([P(x,y) for x,y in poly],fill=(80,235,140,46),outline=(90,235,150,235))
        for l in D['lines']:
            if l['net']=='ANT':
                dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=(255,214,70,255),width=max(3,int(l['w']*S)))
            elif l['L']==1:
                dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=(255,255,255,55),width=max(1,int(l['w']*S)))
        for p in D['pads']:
            bb=padbb(p)
            if not bb: continue
            if bb[2]<X0 or bb[0]>X1 or bb[3]<Y0 or bb[1]>Y1: continue
            a,b=P(bb[0],bb[1]),P(bb[2],bb[3])
            r=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
            col=(255,150,90,255) if p['net']=='ANT' else (170,185,200,200)
            dr.ellipse(r,outline=col,width=2 if p['net']=='ANT' else 1)
        dr.text(P(X0+0.15,Y1-0.6),'L1 顶层：馈线 0.5mm + 禁铜区（仅本层）',font=f,fill=(150,255,180,255))
        dr.text(P(X0+0.15,Y1-1.25),'净空 0.45mm = 介质内波长/3175',font=fs,fill=(160,240,190,230))
    for gx in range(int(X0)+1,int(X1)):
        dr.text(P(gx,Y0+0.12),str(gx),font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",9),fill=(200,200,200,150))
    return im
a=scene('L1'); b=scene('L2')
out=Image.new('RGB',(W*2+10,H),(6,8,10))
out.paste(a,(0,0)); out.paste(b,(W+10,0))
out.save('work/rf_final.png'); print(out.size)
