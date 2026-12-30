import json
from PIL import Image, ImageDraw, ImageFont
U=39.3700787
X0,Y0,X1,Y1=83.2,39.6,97.0,47.9; S=58
W,H=int((X1-X0)*S),int((Y1-Y0)*S)
def parse(arr):
    pts=[];i=0
    while i<len(arr):
        if arr[i]=='L': i+=1; continue
        pts.append((arr[i]/U,arr[i+1]/U)); i+=2
    return pts
def draw(geo_path, regs, title, subtitle):
    G=json.load(open(geo_path,encoding='utf-8'))['value']
    img=Image.new('RGB',(W,H+62),(10,22,40)); dr=ImageDraw.Draw(img,'RGBA')
    P=lambda x,y:((x-X0)*S,(Y1-y)*S)
    for gx in range(int(X0),int(X1)+1): dr.line([P(gx,Y0),P(gx,Y1)],fill=(255,255,255,10))
    for gy in range(int(Y0),int(Y1)+1): dr.line([P(X0,gy),P(X1,gy)],fill=(255,255,255,10))
    polys=[[P(x,y) for x,y in parse(arr)] for arr in regs]
    polys=[p for p in polys if p]
    for pts in polys: dr.polygon(pts,fill=(255,80,80,46))
    for l in G['lines']:
        if l['L']!=1: continue
        if max(l['x1'],l['x2'])<X0-1 or min(l['x1'],l['x2'])>X1+1 or max(l['y1'],l['y2'])<Y0-1 or min(l['y1'],l['y2'])>Y1+1: continue
        c={'ANT':(255,215,60),'GND':(80,150,220)}.get(l['net'],(160,160,170))
        dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=c+(235,),width=max(2,int(l['w']*S)))
    for p in G['pads']:
        if not(X0-1<p['x']<X1+1 and Y0-1<p['y']<Y1+1): continue
        if p['net'] not in ('ANT','GND'): continue
        pd=p['pad']; sh=pd[0]
        if sh=='RECT': w,h=pd[1]/U,pd[2]/U
        else: w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
        c={'ANT':(255,215,60),'GND':(80,150,220)}.get(p['net'],(190,190,190))
        a=P(p['x']-w/2,p['y']+h/2); b=P(p['x']+w/2,p['y']-h/2)
        box=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
        if sh=='RECT': dr.rectangle(box,outline=c+(255,),fill=c+(70,),width=2)
        else: dr.ellipse(box,outline=c+(255,),fill=c+(70,),width=2)
    for pts in polys: dr.line(pts+[pts[0]],fill=(255,90,90,255),width=3)
    f1=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",19); f2=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",13)
    dr.text((10,6),title,font=f1,fill=(255,255,255))
    dr.text((10,33),subtitle,font=f2,fill=(200,210,225))
    dr.text((10,H+6),'黄=ANT馈线(0.5mm)  蓝=顶层GND  红=禁布区  网格 1mm',font=f2,fill=(170,185,205))
    return img
old=json.load(open('RF0.json',encoding='utf-8'))['value']
new=json.load(open('NEWGEO5.json',encoding='utf-8'))['value']
a=draw('NEWGEO4.json',[r['poly'] for r in old['R']],'改前：三块手拼四边形','折弯处边界贴到铜边(0.003mm)，J3圆盘外露，角上净空 0.04~0.45 不均')
b=draw('NEWGEO5.json',[r['poly']['polygon'] for r in new['regions']],'改后：单块 0.45mm 等距包络(82点)','全周净空 0.446~0.45mm，包住两处焊盘，不压任何异网铜')
out=Image.new('RGB',(W*2+12,H+62),(30,40,55))
out.paste(a,(0,0)); out.paste(b,(W+12,0))
out.save('rf_keepout_fix_cmp.png'); print('saved',out.size)
