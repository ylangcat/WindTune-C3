import json,math
D=json.load(open('FINAL0.json',encoding='utf-8'))['value']; U=39.3700787
pads=D['pads']; lines=D['lines']; vias=D['vias']
def padshape(p):
    pd=p['pad']; sh=pd[0]
    if sh=='RECT': w,h=pd[1]/U,pd[2]/U
    elif sh=='OVAL': w,h=max(pd[1]/U,pd[2]/U),min(pd[1]/U,pd[2]/U)
    else: w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
    if (p.get('rot') or 0) in (90,270): w,h=h,w
    return sh,w,h
def d_pt_pad(px,py,p):
    sh,w,h=padshape(p); dx,dy=px-p['x'],py-p['y']
    if sh in ('RECT','OVAL'): return math.hypot(max(abs(dx)-w/2,0),max(abs(dy)-h/2,0))
    return max(0,math.hypot(dx,dy)-w/2)
def seg_pt(x1,y1,x2,y2,px,py):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy)),t
def seg_seg(a,b,c,d):
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    d1=cr(c,d,a); d2=cr(c,d,b); d3=cr(a,b,c); d4=cr(a,b,d)
    if ((d1>0)!=(d2>0)) and ((d3>0)!=(d4>0)): return 0.0
    return min(seg_pt(a[0],a[1],b[0],b[1],c[0],c[1])[0],seg_pt(a[0],a[1],b[0],b[1],d[0],d[1])[0],
               seg_pt(c[0],c[1],d[0],d[1],a[0],a[1])[0],seg_pt(c[0],c[1],d[0],d[1],b[0],b[1])[0])
def min_clear(l, excl_net_match=True):
    a=(l['x1'],l['y1']); b=(l['x2'],l['y2']); best=1e9; who=None
    # other nets lines same layer
    for o in lines:
        if o['id']==l['id'] or o['L']!=l['L']: continue
        if o['net']==l['net']: continue
        d=seg_seg(a,b,(o['x1'],o['y1']),(o['x2'],o['y2'])) - o['w']/2
        if d<best: best=d; who=('line',o['net'],round(o['x1'],2),round(o['y1'],2),round(o['x2'],2),round(o['y2'],2),'w%.2f'%o['w'])
    for p in pads:
        if p['net']==l['net']: continue
        if l['L']==1 and p['L'] not in (1,12): continue
        if l['L']==2 and p['L'] not in (2,12): continue
        # sample along pad? distance from segment to pad: sample points on pad boundary
        sh,w,h=padshape(p)
        pts=[]
        if sh in ('RECT','OVAL'):
            nx=max(2,int(w/0.15)+1); ny=max(2,int(h/0.15)+1)
            for i in range(nx+1):
                pts.append((p['x']-w/2+w*i/nx,p['y']-h/2)); pts.append((p['x']-w/2+w*i/nx,p['y']+h/2))
            for j in range(ny+1):
                pts.append((p['x']-w/2,p['y']-h/2+h*j/ny)); pts.append((p['x']+w/2,p['y']-h/2+h*j/ny))
            # if centerline endpoint inside pad, dist 0
        else:
            r=w/2
            for k in range(0,360,10): pts.append((p['x']+r*math.cos(math.radians(k)),p['y']+r*math.sin(math.radians(k))))
            for t in (0,1):
                pass
        d=min(seg_pt(a[0],a[1],b[0],b[1],x,y)[0] for x,y in pts) if pts else 1e9
        # also pad center inside line body?
        if d<best: best=d; who=('pad',p['net'],p['n'],round(p['x'],2),round(p['y'],2),str(p['pad']))
    for v in vias:
        if v['net']==l['net']: continue
        d=seg_pt(a[0],a[1],b[0],b[1],v['x'],v['y'])[0]-v['d']/2
        if d<best: best=d; who=('via',v['net'],round(v['x'],2),round(v['y'],2))
    return best,who
DANGER=['VBAT_PROT','D_SW','VSYS','+5V']
for l in lines:
    if l['net'] not in DANGER: continue
    if l['w']>=0.79: continue
    d,who=min_clear(l)
    feas=2*(d-0.16)  # keep 0.16 clearance
    print('%-10s L%d w%.2f (%.3f,%.3f)->(%.3f,%.3f) len%.1f | min dist to other-net copper %.3f (%s) -> max w %.2f'%(
        l['net'],l['L'],l['w'],l['x1'],l['y1'],l['x2'],l['y2'],math.hypot(l['x2']-l['x1'],l['y2']-l['y1']),d,who,feas))
