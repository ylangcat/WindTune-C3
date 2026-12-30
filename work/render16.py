import json,sys
from PIL import Image,ImageDraw,ImageFont
G=json.load(open('FINAL16v.json',encoding='utf-8'))
old12=json.load(open('FINAL12.json',encoding='utf-8'))
oldids={s['id'] for s in old12['strs']}
X1,Y1,X2,Y2=0,0,100,70
S=20
W,H=int((X2-X1)*S),int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(215,220,225)); dr=ImageDraw.Draw(img,'RGBA')
P=lambda x,y:((x-X1)*S,(Y2-y)*S)
def fp(mm): return max(6,int(mm*S*1.2))
fontpath="C:/Windows/Fonts/msyh.ttc"
dr.rectangle([P(0,70),P(100,0)],outline=(60,60,60),width=3)
for gx in range(0,101,10):
    dr.line([P(gx,0),P(gx,70)],fill=(0,0,0,25)); dr.text(P(gx+0.2,69.3),str(gx),fill=(80,80,80))
for gy in range(0,71,10):
    dr.line([P(0,gy),P(100,gy)],fill=(0,0,0,25)); dr.text(P(0.2,gy+0.3),str(gy),fill=(80,80,80))
for p in G['pads']:
    x,y=p['x'],p['y']; pd=p['pad']; sh=pd[0]
    if sh=='RECT': w,h=pd[1]/39.37,pd[2]/39.37
    else:
        w=max(pd[1],pd[2]/39.37); h=pd[2]/39.37 if sh=='OVAL' else w
    a=P(x-w/2,y+h/2); b=P(x+w/2,y-h/2)
    dr.rectangle([min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])],fill=(190,140,60,120),outline=(120,90,40))
for v in G['vias']:
    r=v['d']/2*S; px,py=P(v['x'],v['y']); dr.ellipse([px-r,py-r,px+r,py+r],fill=(90,90,90),outline=(50,50,50))
def text(x,y,t,fs,col=(0,0,0,255),rot=0):
    f=ImageFont.truetype(fontpath,fp(fs))
    bb=dr.textbbox((0,0),t,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
    px,py=P(x,y)
    if rot in (90,270):
        tmp=Image.new('RGBA',(int(tw+8),int(th+8)),(0,0,0,0)); d2=ImageDraw.Draw(tmp)
        d2.text((4-bb[0],4-bb[1]),t,font=f,fill=col)
        tmp=tmp.rotate(90 if rot==90 else -90,expand=True)
        img.paste(tmp,(int(px-tmp.width/2),int(py-tmp.height/2)),tmp)
    else:
        dr.text((px-tw/2-bb[0],py-th/2-bb[1]),t,font=f,fill=col)
for s in G['strs']:
    if s['L']!=3: continue
    isnew=s['id'] not in oldids
    col=(0,110,0,255) if isnew else (160,85,0,255)
    text(s['x'],s['y'],s['t'],s['fs'],col,s.get('rot',0))
for c in G['comps']:
    for a in c['attrs']:
        if a['key']=='Designator' and a['vv']:
            text(a['x'],a['y'],a['val'],max(0.6,a['fs']),(0,0,190,255),a.get('rot',0))
img.save('board16.png')
crops={'b16_A':(0,50,30,70),'b16_B':(50,100,30,70),'b16_C':(0,50,0,35),'b16_D':(50,100,0,35),'b16_C22':(60,82,0,12),'b16_C25':(8,26,25,42),'b16_D1':(6,20,33,44)}
for k,(x1,x2,y1,y2) in crops.items():
    c=img.crop((int(x1*S),int((70-y2)*S),int(x2*S),int((70-y1)*S)))
    c=c.resize((c.width*2,c.height*2),Image.LANCZOS) if k in ('b16_C22','b16_C25','b16_D1') else c
    c.save(k+'.png'); print(k,c.size)
