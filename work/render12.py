import json,sys
from PIL import Image,ImageDraw,ImageFont
G=json.load(open('FINAL12.json',encoding='utf-8'))
X1,Y1,X2,Y2=0,0,100,70
S=float(sys.argv[1]) if len(sys.argv)>1 else 12
out=sys.argv[2] if len(sys.argv)>2 else 'board12.png'
W,H=int((X2-X1)*S),int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(10,14,18)); dr=ImageDraw.Draw(img,'RGBA')
P=lambda x,y:((x-X1)*S,(Y2-y)*S)
fontpath="C:/Windows/Fonts/msyh.ttc"
def fs_px(mm): return max(7,int(mm*S*0.95))
# board
dr.rectangle([P(0,70),P(100,0)],outline=(100,180,100,255),width=2)
for gx in range(0,101,5): dr.line([P(gx,0),P(gx,70)],fill=(255,255,255,15))
for gy in range(0,71,5): dr.line([P(0,gy),P(100,gy)],fill=(255,255,255,15))
# pads
COL={'+5V':(255,170,60),'GND':(110,190,255),'MONO':(255,110,190),'ANT':(255,225,80)}
for p in G['pads']:
    x,y=p['x'],p['y']; pd=p['pad']; sh=pd[0]
    w,h=(pd[1]/39.3700787,pd[2]/39.3700787) if sh=='RECT' else (pd[2]/39.3700787,pd[2]/39.3700787)
    if w<0.05 or w>8: w=h=1.0
    c=COL.get(p['net'],(200,200,200))
    a=P(x-w/2,y+h/2); b=P(x+w/2,y-h/2)
    r=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
    dr.rectangle(r,outline=c+(255,),fill=c+(70 if p['L']==12 else 35,),width=1)
# existing silk strings
f_cache={}
def draw_text(x,y,t,mm,col=(255,255,255,255),anchor='mm',rot=0):
    f=ImageFont.truetype(fontpath,fs_px(mm))
    # approximate width
    bb=dr.textbbox((0,0),t,font=f)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]
    px,py=P(x,y)
    if rot in (90,270):
        tmp=Image.new('RGBA',(int(tw+8),int(th+8)),(0,0,0,0))
        d2=ImageDraw.Draw(tmp); d2.text((4-bb[0],4-bb[1]),t,font=f,fill=col)
        tmp=tmp.rotate(90 if rot==90 else -90,expand=True)
        img.paste(tmp,(int(px-tmp.width/2),int(py-tmp.height/2)),tmp)
    else:
        dr.text((px-tw/2-bb[0],py-th/2-bb[1]),t,font=f,fill=col)
for s in G['strs']:
    draw_text(s['x'],s['y'],s['t'],s['fs'],(255,255,255,255) if s['L']==3 else (120,225,240,255),rot=s.get('rot',0))
# designators
for c in G['comps']:
    for a in c['attrs']:
        if a['key']=='Designator' and a['vv']:
            draw_text(a['x'],a['y'],a['val'],max(0.6,a['fs']),(150,255,150,255),rot=a.get('rot',0))
img.save(out); print(out,img.size)
