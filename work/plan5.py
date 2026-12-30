import json, math
U=39.3700787
P=json.load(open('plan4.json',encoding='utf-8'))
D=json.load(open('NEWGEO.json',encoding='utf-8'))['value']
pads=D['pads']; strs=D['strs']; comps=D['comps']
def padbox(p):
    pd=p['pad']; k=pd[0]
    if k=='RECT': w,h=pd[1]/U,pd[2]/U
    elif k in ('ELLIPSE','OVAL','CIRCLE'):
        w=h=(pd[2]/U if len(pd)>2 else pd[1]/U)
    else: w=h=0.8
    return (p['x']-w/2,p['y']-h/2,p['x']+w/2,p['y']+h/2)
def ov(a,b,m=0.0):
    ox=min(a[2],b[2]+m)-max(a[0],b[0]-m); oy=min(a[3],b[3]+m)-max(a[1],b[1]-m)
    return ox*oy if ox>0 and oy>0 else 0.0
def tbox(cx,cy,s,fs,lw):
    w=0.62*fs*len(s)+lw; h=fs
    return (cx-w/2,cy-h/2,cx+w/2,cy+h/2)
bot_pads=[padbox(p) for p in pads if p['L']==12]
topd={t['d']:t for t in P['top']}
top_boxes=[tbox(t['x'],t['y'],t['d'],t['fs'],t['lw']) for t in P['top']]
other_boxes=[tbox(s['x'],s['y'],s['t'],s['fs'],s['lw']) for s in P['top_other']]
MOD=(74.128,7.275,92.128,28.275); BOARD=(0.7,0.7,99.3,69.3)
pinstr=[s for s in strs if s['L']==4 and s['t'] in ('L-IN','GND','R-IN','5V+','5V-','L-','L+','R+','R-')]
placed=[tbox(s['x'],s['y'],s['t'],s['fs'],s['lw']) for s in pinstr]
valstr=[s for s in strs if s['L']==4 and s not in pinstr]
PINL={'L-IN','GND','R-IN','5V+','5V-','L-','L+','R+','R-'}
valstr=[s for s in strs if s['L']==4 and s['t'] not in PINL]
# map to comp via nearest old designator pos
val2comp={s['id']:sorted(P['top'],key=lambda t:(t['x']-s['x'])**2+(t['y']-s['y'])**2)[0]['d'] for s in valstr}
res=[]
order=sorted(valstr,key=lambda s:len(s['t']))
for s in order:
    d=val2comp[s['id']]; t=topd[d]; text=s['t']; fs=s['fs']; lw=s['lw']
    bx,by=t['x'],t['y']
    best=None
    # candidates on grid around designator
    for r10 in range(6,31):      # radius 0.6..3.0 step .1
        r=r10/10
        for ang in range(0,360,15):
            a=math.radians(ang)
            px=round(bx+r*math.cos(a),3); py=round(by+r*math.sin(a),3)
            tb=tbox(px,py,text,fs,lw)
            cost=0.6*r
            # prefer directly below (py<by) or above slightly
            if abs(px-bx)<0.1: cost-=0.15
            if py<by: cost-=0.08
            if tb[0]<BOARD[0] or tb[1]<BOARD[1] or tb[2]>BOARD[2] or tb[3]>BOARD[3]: cost+=500
            for pb in bot_pads:
                if ov(tb,pb,0.18)>0: cost+=200
            for r2 in placed:
                if ov(tb,r2,0.10)>0: cost+=200
            # avoid top designators/other top text overlap (visual)
            for r2 in top_boxes:
                if ov(tb,r2,0.04)>0: cost+=12
            for r2 in other_boxes:
                if ov(tb,r2,0.04)>0: cost+=12
            if ov(tb,(bx-0.35,by-0.35,bx+0.35,by+0.35),0.0)>0: cost+=30
            if best is None or cost<best[0]: best=(cost,px,py,tb,r,ang)
    cost,px,py,tb,r,ang=best; placed.append(tb)
    res.append({'d':d,'sid':s['id'],'text':text,'x':px,'y':py,'fs':fs,'lw':lw,'cost':round(cost,3),'r':r,'ang':ang})
    print('  %-4s %-6s (%6.2f,%6.2f) r%.1f ang%3d cost%.2f'%(d,text,px,py,r,ang,cost))
P['bot_values']=res
json.dump(P,open('plan5.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
