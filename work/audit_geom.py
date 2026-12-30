import json,math
from collections import defaultdict
D=json.load(open('FINAL11.json',encoding='utf-8'))['value']; U=39.3700787
pads=D['pads']; lines=D['lines']; vias=D['vias']
def padshape(p):
    pd=p['pad']; sh=pd[0]
    if sh=='RECT': w,h=pd[1]/U,pd[2]/U
    elif sh=='OVAL': w,h=max(pd[1]/U,pd[2]/U),min(pd[1]/U,pd[2]/U)
    else: w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
    rot=p.get('rot') or 0
    if rot in (90,270): w,h=h,w
    return sh,w,h
def d_pt_pad(px,py,p):
    sh,w,h=padshape(p); dx,dy=px-p['x'],py-p['y']
    if sh in ('RECT','OVAL'):
        return math.hypot(max(abs(dx)-w/2,0),max(abs(dy)-h/2,0))
    return max(0,math.hypot(dx,dy)-w/2)
def seg_pt(x1,y1,x2,y2,px,py):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy)),t
# dangling endpoints
dang=[]
for i,l in enumerate(lines):
    for (x,y) in ((l['x1'],l['y1']),(l['x2'],l['y2'])):
        hit=False
        # pad touching
        for p in pads:
            if p['net']!=l['net']: continue
            if l['L']==1 and p['L'] not in (1,12): continue
            if l['L']==2 and p['L'] not in (2,12): continue
            if d_pt_pad(x,y,p)<=l['w']/2+0.012: hit=True; break
        if hit: continue
        for v in vias:
            if v['net']!=l['net']: continue
            if math.hypot(x-v['x'],y-v['y'])<=v['d']/2+l['w']/2+0.012: hit=True; break
        if hit: continue
        for j,o in enumerate(lines):
            if j==i or o['L']!=l['L'] or o['net']!=l['net']: continue
            d,t=seg_pt(o['x1'],o['y1'],o['x2'],o['y2'],x,y)
            if d<=o['w']/2+l['w']/2+0.012: hit=True; break
        if not hit: dang.append((l['net'],l['L'],round(x,3),round(y,3),l['w'],l['id'][:8]))
print('dangling endpoints:',len(dang))
for d in dang: print('  ',d)
# IPC current capacity (1oz external, IPC-2221)
def capA(wmm,dT,k=0.048):
    wmil=wmm/0.0254
    A=wmil*1.378  # 1oz=1.378mil
    I=k*(dT**0.44)*(A**0.725)
    return I
print('\nIPC-2221 1oz external current (A) for width:')
for w in [0.25,0.27,0.3,0.46,0.5,0.55,0.6,0.7,0.8,1.0]:
    print('  %.2fmm: dT10=%.2fA dT20=%.2fA dT30=%.2fA'%(w,capA(w,10),capA(w,20),capA(w,30)))
# power nets thin segments list
print('\npower net segments <0.8mm:')
for n in ['VBAT','BAT_NEG','VBAT_PROT','D_SW','VSYS','+5V','GND']:
    print('==',n)
    for l in lines:
        if l['net']==n and l['w']<0.79:
            if n=='GND' and l['w']>=0.45 and l['L']==2: continue
            print('   L%d w%.2f (%7.3f,%7.3f)->(%7.3f,%7.3f) len%.1f  %s'%(l['L'],l['w'],l['x1'],l['y1'],l['x2'],l['y2'],math.hypot(l['x2']-l['x1'],l['y2']-l['y1']),l['id'][:8]))
