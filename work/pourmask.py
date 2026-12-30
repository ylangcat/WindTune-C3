import json,math
from PIL import Image,ImageDraw,ImageChops
d=json.load(open('POURED2.json',encoding='utf-8'))
data=json.loads(d['value'])
SC=0.254  # data unit -> mm
W,H=2000,1400  # 20 px/mm
def parse_ring(r):
    pts=[]; i=0; n=len(r)
    while i<n:
        v=r[i]
        if isinstance(v,str):
            cmd=v; i+=1
            if cmd=='L':
                x,y=r[i],r[i+1]; i+=2
                pts.append((x*SC,(70-y*SC)))
            elif cmd=='ARC':
                ang,x,y=r[i],r[i+1],r[i+2]; i+=3
                pts.append((x*SC,(70-y*SC)))
            else:
                i+=1
        else:
            x,y=r[i],r[i+1]; i+=2
            pts.append((x*SC,(70-y*SC)))
    return pts
def build_mask(lay):
    mask=Image.new('1',(W,H),0)
    for p in data:
        if p['layer']!=lay: continue
        for f in p['fills']:
            fm=Image.new('1',(W,H),0)
            for ring in f['poly']:
                pts=[(x*20,y*20) for x,y in parse_ring(ring)]
                if len(pts)<3: continue
                tmp=Image.new('1',(W,H),0)
                ImageDraw.Draw(tmp).polygon(pts,fill=1)
                fm=ImageChops.logical_xor(fm,tmp)
            mask=ImageChops.lighter(mask,fm)
    return mask
import os
for lay in (1,2):
    m=build_mask(lay)
    m.save('pour_L%d_mask.png'%lay)
    print('layer',lay,'copper px',sum(1 for v in m.getdata() if v))
