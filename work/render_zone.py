import json, math, sys
from PIL import Image, ImageDraw, ImageFont
src=sys.argv[1]; X1,Y1,X2,Y2=[float(v) for v in sys.argv[2:6]]; S=float(sys.argv[6]); out=sys.argv[7]
mode=sys.argv[8] if len(sys.argv)>8 else 'all'
D=json.load(open(src,encoding='utf-8'))['value']; U=39.3700787
W,H=int((X2-X1)*S),int((Y2-Y1)*S)
img=Image.new('RGB',(W,H),(12,16,20)); dr=ImageDraw.Draw(img,'RGBA')
P=lambda x,y:((x-X1)*S,(Y2-y)*S)
f=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",12)
fs=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",10)
ft=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",11)
for gx in range(int(X1),int(X2)+1): dr.line([P(gx,Y1),P(gx,Y2)],fill=(255,255,255,16))
for gy in range(int(Y1),int(Y2)+1): dr.line([P(X1,gy),P(X2,gy)],fill=(255,255,255,16))
COL={'+5V':(255,170,60),'GND':(120,200,255),'MONO':(255,110,190),'ANT':(255,225,80),
     'SPK_L+':(120,255,120),'SPK_L-':(90,230,160),'SPK_R+':(200,255,120),'SPK_R-':(255,220,120),
     'PAM_L':(150,255,120),'PAM_R':(180,140,255)}
if mode in ('all','copper'):
    for l in D['lines']:
        if l['L']!=1: continue
        if max(l['x1'],l['x2'])<X1 or min(l['x1'],l['x2'])>X2 or max(l['y1'],l['y2'])<Y1 or min(l['y1'],l['y2'])>Y2: continue
        c=COL.get(l['net'],(140,140,140))
        dr.line([P(l['x1'],l['y1']),P(l['x2'],l['y2'])],fill=c+(220,),width=max(1,int(l['w']*S)))
    for p in D['pads']:
        x,y=p['x'],p['y']
        if not(X1-1<=x<=X2+1 and Y1-1<=y<=Y2+1): continue
        pd=p.get('pad') or ['ELLIPSE',0,0]; sh=pd[0]
        if sh=='RECT': w,h=pd[1]/U,pd[2]/U
        else: w,h=pd[2]/U,pd[2]/U
        if w<0.05 or w>8: w=h=1.0
        c=COL.get(p['net'],(205,205,205))
        a=P(x-w/2,y+h/2); b=P(x+w/2,y-h/2); r=[min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])]
        dr.rectangle(r,outline=c+(255,),fill=c+(55 if p['L']==12 else 22,),width=2 if p['L']==12 else 1)
        dr.text((r[0]+2,r[1]+1),'%s.%s'%(p['n'],p['net'][:4]),font=fs,fill=c+(240,))
    for c in D['comps']:
        if not(X1-1<=c['x']<=X2+1 and Y1-1<=c['y']<=Y2+1): continue
        a=P(c['x']-0.3,c['y']+0.3); b=P(c['x']+0.3,c['y']-0.3)
        dr.line([a,b],fill=(255,255,255,120),width=1)
        dr.text((a[0],b[1]+1),c['d'],font=fs,fill=(255,240,160,220))
if mode in ('all','silk'):
    for s in D['strs']:
        if not(X1-1<=s['x']<=X2+1 and Y1-1<=s['y']<=Y2+1): continue
        px,py=P(s['x'],s['y'])
        t=s['t']; col=(250,250,250,255) if s['L']==3 else (120,220,230,235)
        # 以中心点绘制
        bb=dr.textbbox((0,0),t,font=ft); w=bb[2]-bb[0]; h=bb[3]-bb[1]
        dr.text((px-w/2,py-h/2-2),t,font=ft,fill=col)
        dr.ellipse([px-2,py-2,px+2,py+2],fill=(255,90,90,200) if s['L']==3 else (90,160,255,200))
dr.text((6,4),'x %.1f..%.1f  y %.1f..%.1f  S=%.0f'%(X1,X2,Y1,Y2,S),font=f,fill=(220,220,220,220))
img.save(out); print(out,img.size)
