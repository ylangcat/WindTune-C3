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

# 候选新路径：(89.914,51.359) -> (88.3,49.9) -> (88.3,31.0) -> (89.914,29.514)
PATH = [((89.9142,51.3589),(88.30,49.70)), ((88.30,49.70),(88.30,31.20)), ((88.30,31.20),(89.9142,29.5142))]
print('== 新路径各段的可加宽上限 (底层, CLR=0.155)')
for seg in PATH:
    L = math.hypot(seg[1][0]-seg[0][0], seg[1][1]-seg[0][1])
    near=[]
    for l in D['lines']:
        if l['L'] not in (0,2,12): continue
        d=seg_seg(seg,(l['x1'],l['y1'],l['x2'],l['y2'])) - l['w']/2
        near.append((round(d,3),'LINE',l['net'],'L'+str(l['L']),round(l['w'],2),(l['x1'],l['y1'],l['x2'],l['y2'])))
    for p in D['pads']:
        if p['L'] not in (0,2,12): continue
        s=p.get('pad') or ['RECT',40,40,0]
        r=(s[1] if s[0] in ('ELLIPSE','OVAL') else s[1]/U)/2.0
        d=pt_seg(seg[0][0],seg[0][1],seg[1][0],seg[1][1],p['x'],p['y'])-r
        near.append((round(d,3),'PAD',p['net'],p['c']+'.'+str(p['n']),round(r*2,2),(p['x'],p['y'])))
    for v in D['vias']:
        r=(v['dia'] or 0.6)/2
        d=seg_seg(seg,(v['x'],v['y'],v['x'],v['y']))-r
        near.append((round(d,3),'VIA',v['net'],'-',round(r*2,2),(v['x'],v['y'])))
    near.sort()
    print('\n seg (%.2f,%.2f)->(%.2f,%.2f) len=%.2f'%(seg[0][0],seg[0][1],seg[1][0],seg[1][1],L))
    for n in near[:6]:
        lim = ''
        if n[0] > 0:
            lim = ' wmax=%.2f' % (2*(n[0]-0.155))
        print('   %7.3f %s %-10s %s  %s'%(n[0],n[1],n[2],n[3],lim))
