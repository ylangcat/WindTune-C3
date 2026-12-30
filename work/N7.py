import json, math
D = json.load(open(r'geoN.json', encoding='utf-8'))['value']
U = 39.3700787

def pt_seg(ax,ay,bx,by,px,py):
    dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
    if L2==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L2))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))

def seg_seg(a,b):
    ax,ay,bx,by=a; cx,cy,dx_,dy_=b
    def ccw(x1,y1,x2,y2,x3,y3): return (y3-y1)*(x2-x1) > (y2-y1)*(x3-x1)
    if ccw(ax,ay,bx,by,cx,cy)!=ccw(ax,ay,bx,by,dx_,dy_) and ccw(cx,cy,dx_,dy_,ax,ay)!=ccw(cx,cy,dx_,dy_,bx,by):
        return 0.0
    return min(pt_seg(ax,ay,bx,by,cx,cy),pt_seg(ax,ay,bx,by,dx_,dy_),
               pt_seg(cx,cy,dx_,dy_,ax,ay),pt_seg(cx,cy,dx_,dy_,bx,by))

tgt = [l for l in D['lines'] if l['net']=='+5V' and 89.0<l['x1']<90.5 and 89.0<l['x2']<90.5]
print('候选 +5V 竖段:')
for l in tgt: print(' ',l)
for t in tgt:
    seg=(t['x1'],t['y1'],t['x2'],t['y2'])
    near=[]
    for l in D['lines']:
        if l['id']==t['id']: continue
        d=seg_seg(seg,(l['x1'],l['y1'],l['x2'],l['y2'])) - l['w']/2
        near.append((round(d,3),'LINE',l['net'],'L'+str(l['L']),round(l['w'],2),(l['x1'],l['y1'],l['x2'],l['y2'])))
    for p in D['pads']:
        s=p.get('pad') or ['RECT',40,40,0]
        r = (s[1] if s[0] in ('ELLIPSE','OVAL') else s[1]/U)/2.0
        d=pt_seg(seg[0],seg[1],seg[2],seg[3],p['x'],p['y'])-r
        near.append((round(d,3),'PAD',p['net'],'L'+str(p['L']),round(r*2,2),p['c']+'.'+p['n']))
    for v in D['vias']:
        d=seg_seg(seg,(v['x'],v['y'],v['x'],v['y']))-(v["dia"] or 0.6)/2
        near.append((round(d,3),'VIA',v['net'],'-',round((v["dia"] or 0.6),2),(v['x'],v['y'])))
    near.sort()
    print('\n=== (%s,%s)->(%s,%s) w=%.3f  最近8个障碍:'%(t['x1'],t['y1'],t['x2'],t['y2'],t['w']))
    for n in near[:8]: print('   ',n)
